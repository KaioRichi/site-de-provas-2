import json
import unittest
from unittest.mock import patch

import server


def request_data(**overrides):
    data = {
        "subject": "Biologia",
        "topics": "Genética mendeliana e heredogramas.",
        "period": "3º período",
        "shift": "Noturno",
        "objective_count": 1,
        "objective_points": 0.5,
        "discursive_count": 1,
        "discursive_points": 3,
    }
    data.update(overrides)
    return data


def generated_data(**overrides):
    result = {
        "title": "Avaliação de Genética",
        "objectiveQuestions": [{
            "prompt": "Qual alternativa descreve a primeira lei de Mendel?",
            "options": [
                {"label": "A", "text": "Segregação dos alelos."},
                {"label": "B", "text": "Mutação obrigatória."},
            ],
            "answer": "A",
        }],
        "discursiveQuestions": [{
            "prompt": "Explique a segregação dos alelos.",
            "rubric": "Relaciona alelos e formação dos gametas.",
        }],
    }
    result.update(overrides)
    return result


class ValidateRequestTests(unittest.TestCase):
    def test_rejects_zero_questions(self):
        with self.assertRaisesRegex(server.RequestError, "pelo menos uma questão"):
            server.validate_request(request_data(objective_count=0, discursive_count=0))

    def test_rejects_counts_above_limit(self):
        with self.assertRaisesRegex(server.RequestError, "entre 0 e 40"):
            server.validate_request(request_data(objective_count=41))

    def test_rejects_zero_points_when_questions_exist(self):
        with self.assertRaisesRegex(server.RequestError, "maior que zero"):
            server.validate_request(request_data(objective_points=0))


class ValidateGeneratedExamTests(unittest.TestCase):
    def test_applies_requested_points_to_generated_questions(self):
        exam = server.validate_generated_exam(generated_data(), server.validate_request(request_data()))
        self.assertEqual(exam["objectiveQuestions"][0]["points"], 0.5)
        self.assertEqual(exam["discursiveQuestions"][0]["points"], 3.0)

    def test_rejects_wrong_number_of_questions(self):
        result = generated_data(discursiveQuestions=[])
        with self.assertRaisesRegex(server.RequestError, "quantidade diferente"):
            server.validate_generated_exam(result, server.validate_request(request_data()))

    def test_rejects_answer_key_missing_from_options(self):
        result = generated_data()
        result["objectiveQuestions"][0]["answer"] = "C"
        with self.assertRaisesRegex(server.RequestError, "não corresponde"):
            server.validate_generated_exam(result, server.validate_request(request_data()))


class OpenAIRequestTests(unittest.TestCase):
    def test_sends_consent_scoped_inputs_and_parses_responses_output(self):
        output = {
            "output": [{
                "type": "message",
                "content": [{"type": "output_text", "text": json.dumps(generated_data())}],
            }],
        }

        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def read(self):
                return json.dumps(output).encode("utf-8")

        with patch.object(server, "urlopen", return_value=FakeResponse()) as mocked_urlopen:
            exam = server.generate_exam(request_data(), "test-key")

        self.assertEqual(exam["title"], "Avaliação de Genética")
        request = mocked_urlopen.call_args.args[0]
        body = json.loads(request.data.decode("utf-8"))
        self.assertEqual(body["model"], server.DEFAULT_MODEL)
        self.assertFalse(body["store"])
        self.assertIn("Biologia", body["input"])
        self.assertNotIn("student", body["input"].lower())
        self.assertEqual(request.get_header("Authorization"), "Bearer test-key")

    def test_requires_api_key(self):
        with self.assertRaisesRegex(server.RequestError, "OPENAI_API_KEY"):
            server.generate_exam(request_data(), "")


if __name__ == "__main__":
    unittest.main()
