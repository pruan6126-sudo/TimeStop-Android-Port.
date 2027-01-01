# TimeStop — Android Port

Projeto de investigação e reconstrução técnica para portar a build Windows de **TimeStopWindows** para Android.

## Objetivo

Preparar uma build Android ARM64 a partir de um projeto Unity recuperável, preservando os elementos neutros de jogabilidade e a compatibilidade visual/técnica que puderem ser restaurados com segurança.

## Estado atual

- [x] Build Windows original inspecionada; Unity **2022.1.23f1** identificada.
- [x] Assemblies, recursos serializados e sistemas neutros de gameplay analisados.
- [x] Mapeamento inicial dos controles mobile documentado.
- [x] Protótipo neutro independente criado em Godot 4.4.1.
- [x] Workflow remoto sem licença Unity configurado para exportar Android ARM64.
- [x] Primeiro APK Android de teste compilado e validado estruturalmente.
- [x] APK instalado e aberto no Moto G54 (primeira confirmação visual recebida).
- [ ] Validar no dispositivo movimento, câmera, interação, foco, pausa e parada do tempo.
- [ ] Refinar controles e comportamento com base nos testes reais.
- [ ] Avaliar os próximos passos de reconstrução neutra após os testes.

**Importante:** o APK atual é um protótipo Android independente em Godot, não uma conversão completa do jogo Windows. A build original é um player compilado, sem o projeto Unity editável e suas cenas-fonte.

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
