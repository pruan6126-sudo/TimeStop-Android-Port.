# TimeStop — Android Port

Projeto de investigação e reconstrução técnica para portar a build Windows de **TimeStopWindows** para Android.

## Objetivo

Produzir uma build Android ARM64 que preserve, tanto quanto tecnicamente possível, os recursos, a identidade visual, as cenas e as mecânicas originais. O escopo deste repositório é compatibilidade de plataforma, compilação e entrada por toque — não um remake.

## Estado atual

- [x] Build Windows original inspecionada.
- [x] Versão da Unity identificada: **2022.1.23f1**.
- [x] Assemblies gerenciados e recursos serializados identificados.
- [x] Plugin Burst nativo Windows x86-64 identificado.
- [x] Roteiro de recuperação e ferramentas documentados.
- [ ] Recuperar o projeto Unity e as cenas a partir da build.
- [ ] Decompilar e revisar o código gerenciado.
- [ ] Preparar dependências e plugins para Android ARM64.
- [ ] Mapear controles de teclado/mouse para toque.
- [ ] Compilar e testar APK em dispositivo Android.

**Ainda não existe APK.** A build recebida é um player Windows, não um projeto Unity editável. Não se deve tratar o executável Windows como se fosse um APK.

## Requisitos conhecidos

- Unity: 2022.1.23f1 (ou versão compatível validada).
- Android: ARM64.
- Android Build Support, SDK, NDK e JDK compatíveis com a versão da Unity.
- Revisão do plugin nativo Burst fornecido apenas para Windows x86-64.

## Documentação

- [Inventário técnico](docs/technical-inventory.md) — conteúdo da build original e impedimentos conhecidos.
- [Roteiro do port](docs/port-roadmap.md) — etapas e critérios de validação.
- [Plano de recuperação e ferramentas](docs/recovery-tooling.md) — AssetRipper, UnityPy, ILSpy e sequência de trabalho.
- [Segunda inspeção do ZIP](docs/second-inspection.md) — integridade, configuração de inicialização e evidências adicionais.

## Arquivos originais

A build original não é armazenada neste repositório neste primeiro momento. Ela contém cerca de 73 MB compactados e deve ser tratada como material de origem; arquivos binários grandes podem exigir Git LFS ou GitHub Releases, conforme a necessidade e os direitos de distribuição.

## Transparência

Nenhum arquivo neste repositório representa um port concluído. Cada etapa será marcada como concluída somente após evidência técnica e, para a build, teste real.


## Inspeção automatizada

Foi adicionado um workflow manual do GitHub Actions em [Unity build inspection](.github/workflows/unity-inspection.yml). Ele valida o ZIP e gera um relatório de metadados Unity sem exportar mídias ou conteúdo do jogo. Para executá-lo, primeiro é necessário publicar o ZIP original como um asset de uma GitHub Release e informar a URL direta de download no campo `archive_url`. O resultado fica disponível como artifact do workflow por 14 dias.

O workflow ainda não recupera um projeto Unity editável nem compila APK; é uma primeira etapa automatizada de diagnóstico.
