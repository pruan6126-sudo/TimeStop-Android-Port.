# TimeStop — Android Port

Projeto de portabilidade da build original de **TimeStopWindows** para Android, partindo dos dados da build Unity e priorizando a recuperação dos sistemas neutros originais.

## Objetivo

Fazer o jogo original funcionar em Android ARM64, preservando tanto quanto tecnicamente possível seus sistemas originais de movimento, câmera, interação, foco, pausa e parada do tempo. Não tratar um protótipo independente como se fosse o port.

## Estado real

- [x] Build Windows original inspecionada; Unity **2022.1.23f1** identificada.
- [x] Assemblies gerenciados, arquivos serializados e plugin nativo Windows x86-64 inventariados.
- [x] Sistemas neutros de movimento, câmera, input, pausa, foco e parada do tempo analisados.
- [x] Mapeamento inicial dos PlayerInput e callbacks serializados.
- [x] Mapeamento parcial dos objetos Player, Main Camera, Focus, Watch e PauseCanvas.
- [x] Ferramenta adicional de inspeção da hierarquia neutra adicionada ao workflow.
- [ ] Executar a nova inspeção estrutural na build original.
- [ ] Recuperar uma estrutura Unity editável limitada aos sistemas neutros.
- [ ] Resolver dependências e incompatibilidades específicas de Android.
- [ ] Gerar o primeiro APK do jogo original.

**Ainda não existe um APK do jogo original.** O APK Godot gerado anteriormente é um protótipo independente e está pausado; ele não é o port e não será usado como substituto do jogo.

## Limitação técnica principal

O ZIP disponível contém uma build Unity compilada para Windows, não o projeto-fonte editável. Não inclui a pasta original `Assets/`, cenas-fonte `.unity` ou `ProjectSettings/`. Por isso, não é possível simplesmente trocar a plataforma do executável. É necessário recuperar uma estrutura Unity utilizável a partir dos dados serializados e do código gerenciado disponível.

Também foi identificado um plugin Burst nativo Windows x86-64, que não pode ser carregado diretamente em Android ARM64. Sua dependência precisa ser resolvida antes da compilação final.

## Prioridade de trabalho

1. Recuperar e documentar a estrutura das cenas e componentes neutros da build original.
2. Montar um projeto Unity mínimo com os sistemas originais recuperáveis.
3. Resolver as dependências Android e adaptar os controles originais para touchscreen.
4. Compilar o port Android ARM64.

O trabalho estrutural evita exportar payloads de conteúdo sexual explícito; o escopo de recuperação é limitado aos sistemas neutros de jogabilidade e infraestrutura.

## Documentação

- [Inventário técnico](docs/technical-inventory.md)
- [Roteiro do port original](docs/port-roadmap.md)
- [Plano de recuperação e ferramentas](docs/recovery-tooling.md)
- [Mapeamento de controles mobile](docs/android-touch-control-plan.md)
- [Construção Godot anterior — protótipo pausado](docs/godot-android-build.md)

## Transparência

Nenhuma inspeção, compilação ou validação será marcada como concluída sem evidência verificável. A análise de código já feita ajuda a recuperar o comportamento original, mas não equivale a ter recuperado as cenas nem a ter compilado o jogo.
