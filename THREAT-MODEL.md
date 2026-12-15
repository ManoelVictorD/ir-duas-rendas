# Threat Model — ir-duas-rendas

## Ativos

- Integridade da projeção publicada: um número errado pode fazer alguém
  perder o prazo do PGBL ou reservar errado para o ajuste.
- Privacidade do visitante: rendas informadas na demo nunca saem do
  navegador (sem backend, sem coleta, exportação local via Blob).
- Credibilidade do autor (portfólio público), conta GitHub e CI.

## Superfícies

1. **Demo estática** (Pages): entradas numéricas e nomes de fonte locais;
   exportação CSV/JSON/texto gerada no cliente.
2. **CSVs de entrada**: tratados como não confiáveis no build.
3. **Dependências Python** (duckdb, polars, pyarrow) e **actions**.

## Ameaças e mitigações (OWASP Top 10:2025)

| Categoria | Avaliação | Mitigação |
|---|---|---|
| A01 Broken Access Control | N/A — sem backend/contas | Demo somente leitura, cálculo local |
| A02 Cryptographic Failures | Baixo | HTTPS do Pages; nenhum dado sensível coletado |
| A03 Injection | CSV hostil / fórmula na exportação / XSS via nome da fonte | Validação estrita, neutralização de fórmula no CSV exportado, escape de HTML, fuzzing (A46) |
| A04 Insecure Design | Estimativa virar "fato oficial" | Trava estrutural: parâmetro "oficial" é proibido na validação; faixas editáveis declaradas estimativa; cenário declarado sintético |
| A05 Security Misconfiguration | Headers do Pages | CSP via meta (sem frame-ancestors, A39), frame-buster, security.txt (A50) |
| A06 Vulnerable Components | Dependências/actions | pip-audit, Dependabot com cooldown, Socket, SBOM, SHA pins + actions.lock, Scorecard |
| A07 Auth Failures | N/A | Sem autenticação |
| A08 Software/Data Integrity | Build adulterado | CI reconstrói e compara `metricas.json`; hashes SHA-256 dos CSVs brutos |
| A10 SSRF | N/A | Nenhuma requisição a partir de entrada do usuário |

## Cobertura A57–A64

- A57 catálogo: superfícies acima mapeadas; gap nomeado = canário A49
  pendente de plantio (ressalva), sem cobertura absoluta declarada.
- A58 ASVS: nível proporcional a demo estática sem dados pessoais.
- A59 LLM/agente: N/A — sem IA no produto.
- A60 KEV∩inventário: dependências mínimas e auditadas no CI.
- A61 SLSA: sem release de artefato; SBOM publicado no CI.
- A62 superfícies: demo, CSVs, dependências, actions (acima).
- A63 humano: exportação leva ressalva de estimativa para o contador.
- A64 resposta exercitada: `INCIDENT-RESPONSE.md` com passos e trava
  de regressão obrigatória.

## Riscos residuais aceitos e registrados

- **Faixas de estimativa**: declarado em toda a interface; não é
  exceção de segurança, é limite de dado — a tabela oficial vigente
  fica em `a_verificar.csv` para conferência na fonte.
- **Headers no Pages**: compensação CSP via meta + frame-buster;
  findings de header do ZAP MEDIUM/LOW não falham o gate (HIGH falha).

## Auditoria adversarial (A54)

Reconhecimento da superfície, caça por categoria (auth N/A, dados,
injeção de CSV/fórmula, XSS na demo) e validação cética de cada achado.
Fuzzing cobre bytes aleatórios, NUL, UTF-8 inválido, colunas excedentes,
fórmulas e campo gigante.

## Cobertura por catálogo (A57–A64) — auditoria quíntupla 15/12/2026

Catálogo canônico de 40 ameaças: OWASP Top10/ASVS/API/LLM/Agentic,
MITRE ATT&CK/ATLAS, CWE Top25, SSDF, SLSA, KEV. Cobertura por superfície,
nunca absoluta. ASVS proporcional ao risco (A58); LLM/MCP N/A sem IA no
produto (A59); KEV∩inventário via alertas/Dependabot (A60); SLSA sem
release binária = N/A registrado (A61); humano: voz/vídeo não autenticam,
callback em número conhecido (A63); resposta em INCIDENT-RESPONSE (A64).
Toda vulnerabilidade, ainda que improvável, entra na matriz ou é N/A por
superfície inexistente.

| # | Ameaça (catálogo) | Aplicação | Prevenção/detecção/teste/evidência ou motivo do N/A |
|---|---|---|---|
| 1 | Broken Access Control/IDOR/BOLA | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 2 | Misconfiguration/headers/CSP | aplicável | CSP via meta sem frame-ancestors + frame-buster; ZAP baseline no CI (A43) |
| 3 | Supply chain/pacote malicioso | aplicável | lockfile + Dependabot + SCA/Socket/SBOM no CI; actions pinadas por SHA + actions.lock |
| 4 | Injection | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 5 | XSS | aplicável | renderização só textContent; CSV importado com tetos e rejeição de marcação; testes de segurança |
| 6 | SSRF | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 7 | Auth quebrada/credential stuffing | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 8 | Phishing/deepfake IA (humano) | aplicável | humano: callback em número conhecido; voz/vídeo não autenticam (A63) |
| 9 | Segredo vazado | aplicável | Gitleaks + TruffleHog + push protection + pre-commit no CI |
| 10 | Crypto fraca/JWT | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 11 | Desserialização/upload/path traversal | aplicável | CSV local não confiável: tetos de tamanho/linhas, validação e fuzz |
| 12 | XXE/zip-slip | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 13 | Rate limit/custo/DoS | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 14 | Prompt injection | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 15 | Excessive agency/tool misuse MCP | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 16 | Tool poisoning/memória/RAG | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 17 | Vazamento prompt/PII em LLM | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 18 | Modelo ML malicioso/pickle | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 19 | CI/CD poisoning/PPE | aplicável | workflows com permissions mínimas, timeout, SHA pin e CODEOWNERS (workflows + config de agente) |
| 20 | Conta bot/GitHub roubada | aplicável | conta do mantenedor: MFA/passkey e revisão de sessões (processo, INCIDENT-RESPONSE) |
| 21 | KEV sem patch | aplicável | Dependabot/alertas de vulnerabilidade monitorados; KEV∩inventário (A60) |
| 22 | Container/K8s privilegiado | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 23 | Cloud IAM/rede exposta | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 24 | IoT credencial/OTA/debug | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 25 | Mobile storage/pinning | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 26 | Desktop auto-update/segredo binário | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 27 | Insider/offboarding | aplicável | projeto de um mantenedor; acesso revogado em offboarding de colaboradores |
| 28 | Físico: tela/dispositivo | aplicável | tela/dispositivo do visitante fora do controle do site; sem dado persistido |
| 29 | Privacidade/LGPD/RIPD | aplicável | sem coleta nem dado pessoal; cálculo local no navegador (minimização) |
| 30 | Webhook replay/pagamento | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 31 | Race/TOCTOU | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 32 | DNS/domain takeover/email spoof | aplicável | Pages do GitHub; security.txt e monitoramento de uptime |
| 33 | Localhost/dev server exposto | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 34 | Extensão editor/navegador | aplicável | extensão maliciosa lê a página: sem dado sensível persistido nem segredo no cliente |
| 35 | Malware que chama LLM/agente atacante | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 36 | Data poisoning/backdoor | aplicável | dado de exemplo rotulado e regra com fonte/data; integridade testada |
| 37 | Roubo de modelo/inferência | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 38 | Backup/ransomware/restore | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 39 | Log forjado/ausente | N/A | superfície inexistente neste repo — nunca por improbabilidade |
| 40 | Licença/acessibilidade/performance | aplicável | licença MIT; acessibilidade/performance como GAP nomeado na matriz A65 quando sem evidência |

## Canary token (A49)

Tripwire de deteccao plantado neste repositorio (URL unica no README e no
THREAT-MODEL). Nunca acessar para testar — acessar dispara o alarme.

https://canarytokens.com/tags/stuff/jshk0shn30baatk2czlj8y75v/post.jsp
