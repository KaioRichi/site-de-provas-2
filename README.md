# Portal acadêmico local

## Iniciar

É necessário Python 3.10 ou superior. Copie `.env.example` para `.env`, escolha o provedor e preencha a chave. O servidor carrega esse arquivo ao iniciar; ele é ignorado pelo Git e a chave não é enviada ao navegador. Não use chaves que já foram compartilhadas em conversas: revogue-as no painel do provedor e gere uma nova.

```powershell
Copy-Item .env.example .env
# Edite .env e preencha GEMINI_API_KEY com uma chave nova.
python server.py
```

Ao iniciar `server.py`, o portal abre automaticamente em `http://127.0.0.1:8766/`, na tela de login. Para interromper o servidor, pressione `Ctrl+C` no terminal.

O Gemini usa `gemini-3.5-flash-lite` por padrão. Para OpenAI, no `.env` defina `AI_PROVIDER=openai` e preencha `OPENAI_API_KEY`; o modelo padrão é `gpt-4o-mini`. Variáveis já definidas no ambiente do processo têm prioridade sobre o `.env`.

## Contas e dados compartilhados

Na tela inicial, cada professor pode criar uma conta com e-mail e senha de pelo menos 8 caracteres. As contas autenticam no servidor. Provas, materiais, alunos e correções ficam privados por perfil no banco `portal.sqlite3`, criado ao lado de `server.py`. Faça cópia desse arquivo para backup. A sessão expira após 14 dias. Anexos binários ainda ficam no armazenamento local do navegador que os enviou.

O Apoio Acadêmico entra com `apoioacademico@univc.br` e a senha inicial configurada no portal. Esse perfil recebe provas enviadas para análise e pode aprovar para aplicação ou solicitar que o professor refaça, com observações. A aprovação é necessária para publicar uma prova.

Para permitir acesso a outros computadores da rede, execute o servidor em ambiente hospedado acessível pelos professores; o modo padrão escuta apenas em `127.0.0.1`.
## Geração de prova

No formulário, informe a matéria, período, turno, conteúdo/assuntos e instruções pedagógicas opcionais. Defina quantidades e valores, confira o provedor indicado no consentimento e selecione **Gerar questões com IA**. A IA devolve os enunciados, alternativas, gabarito e critérios discursivos; o professor pode revisar e editar tudo antes de enviar a prova para análise do Apoio Acadêmico. Após a aprovação, a avaliação fica publicada.

Matéria, conteúdo, instruções do professor, período, turno, quantidades e valores são enviados ao provedor indicado no formulário somente quando o professor solicita a geração. Arquivos anexados à prova, nomes/matrículas de alunos e fotos de respostas não são enviados para esse endpoint. O Gemini usa `generateContent` com saída JSON estruturada; a integração OpenAI usa a API Responses com armazenamento da resposta desativado (`store: false`). Consulte as políticas de retenção e privacidade do provedor configurado.

O modelo pode errar. Revise enunciados e gabarito antes de publicar. A chave é lida do ambiente pelo servidor local e nunca enviada ao navegador.

## Testes locais

```powershell
python -m unittest discover -s tests -v
```
