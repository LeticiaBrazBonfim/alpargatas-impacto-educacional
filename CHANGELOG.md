# Changelog

## 20/12/2026 — Publicação da refatoração

- **Adicionado.** Dashboard na Vercel com trajetória da TDI e presença documentada. O pacote `consulta-site-kwoek9q0` reúne 77.982 linhas de TDI e 13 presenças.
- **Operacional.** Atualização pública por ambiente, com validação antes de ativar a base. O pacote usa uma lista de fontes aprovadas e um manifesto da versão. O CI confere os contratos com dados sintéticos.
- **Corrigido.** Os CSVs públicos mantêm finais de linha LF para reproduzir os hashes conferidos na publicação.

[Registro da publicação e do retorno à versão anterior](PLANO_MELHORIAS.md#s08-t03--publicar-a-versão-autorizada-e-fechar-aceite-s05).

## Referências anteriores

- `consulta-site-20261219-v1` identifica a base local validada na S04-T01. [Evidência da base local](dbt_transformations/GUIA_INTERNO.md#evidência-de-execução-da-s04-t01).
- A tag `v1.0.0` identifica a entrega acadêmica anterior. [Release acadêmica](https://github.com/LeticiaBrazBonfim/cdn-alpargatas-evasao-escolar/releases/tag/v1.0.0).
