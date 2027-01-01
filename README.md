# TimeStop — Android Port

Projeto de investigação e reconstrução técnica para portar a build Windows de **TimeStopWindows** para Android.

## Objetivo

Preparar uma build Android ARM64 a partir de um projeto Unity recuperável, preservando os elementos neutros de jogabilidade e a compatibilidade visual/técnica que puderem ser restaurados com segurança.

## Estado atual

- [x] Build Windows original inspecionada.
- [x] Versão da Unity identificada: **2022.1.23f1**.
- [x] Assemblies gerenciados e recursos serializados identificados.
- [x] Tipos e sistemas neutros de gameplay revisados por decompilação.
- [x] Hierarquia de cena neutra mapeada parcialmente.
- [x] Mapeamento inicial de entrada mobile documentado.
- [x] Primeiro helper C# para bindings de gamepad virtual adicionado.
- [ ] Recuperar/reconstruir um projeto Unity editável e validar as cenas.
- [ ] Integrar e compilar o helper no Unity Editor.
- [ ] Preparar dependências e plugins para Android ARM64.
- [ ] Montar e testar a HUD touchscreen.
- [ ] Compilar e testar APK em dispositivo Android.
- [x] Preparar workflow remoto para gerar a cena neutra e compilar APK Android via GameCI.
- [ ] Configurar licença Unity Personal no GitHub Actions e executar a primeira compilação remota.

**Ainda não existe APK.** A build recebida é um player Windows, não um projeto Unity editável. O código em `reconstruction/` é um scaffold de compatibilidade, não um projeto Unity completo.

## Requisitos conhecidos

- Unity: 2022.1.23f1 (ou versão compatível validada).
- Android: ARM64.
- Android Build Support, SDK, NDK e JDK compatíveis com a versão da Unity.
- Auditoria de plugins nativos Windows x86-64.
- Projeto recuperado e dependências de Input System/Zenject disponíveis.

## Documentação

- [Inventário técnico](docs/technical-inventory.md) — conteúdo da build original e impedimentos conhecidos.
- [Roteiro do port](docs/port-roadmap.md) — etapas e critérios de validação.
- [Plano de recuperação e ferramentas](docs/recovery-tooling.md) — AssetRipper, UnityPy, ILSpy e sequência de trabalho.
- [Segunda inspeção do ZIP](docs/second-inspection.md) — integridade e evidências adicionais.
- [Mapeamento de controles mobile](docs/mobile-input-mapping.md) — bindings existentes e scaffold de entrada por toque.

## Inspeção automatizada

O workflow manual [Unity build inspection](.github/workflows/unity-inspection.yml) valida o ZIP e gera relatórios de metadados, hierarquia neutra e código gerenciado selecionado. Os artifacts ficam disponíveis por 14 dias.

O workflow não recupera sozinho um projeto Unity editável nem compila APK.

O workflow [Build neutral Android prototype](.github/workflows/build-android-prototype.yml) compila apenas o sandbox neutro em `prototype/`. Ele exige os secrets `UNITY_LICENSE`, `UNITY_EMAIL` e `UNITY_PASSWORD`; veja [Remote Android build](docs/remote-android-build.md). Ainda não há APK gerado.

## Transparência

Nenhuma etapa de compilação ou teste em dispositivo será marcada como concluída sem evidência verificável. O helper de entrada mobile ainda não foi compilado no Unity Editor nem ligado a uma cena.
