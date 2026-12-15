# Resposta a incidentes — ir-duas-rendas

1. **Detectar**: CI/ZAP/uptime falhando, alerta de secret scanning ou
   canário A49 disparado (quando plantado).
2. **Conter**: revogar o segredo exposto na origem (nunca só apagar o
   commit), pausar deploy do Pages se a demo estiver adulterada.
3. **Corrigir**: commit corretivo via API, CI verde no novo HEAD,
   Pages reverificado (200 + CSP + console).
4. **Registrar**: causa, impacto e trava de regressão no THREAT-MODEL e
   no CHANGELOG; achado vira teste/trava na mesma passada.
5. **Comunicar**: canal privado de vulnerabilidades do GitHub
   (Private Vulnerability Reporting) para relatos externos.
