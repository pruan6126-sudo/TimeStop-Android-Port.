# Roteiro técnico do port Android

## Objetivo principal

Portar a build original de Time Stop para Android. O trabalho deve partir dos dados e sistemas da build Unity original; o protótipo Godot é apenas um experimento separado e está pausado. Não deve ser tratado como substituto do jogo.

## Princípios

1. Priorizar recuperação da estrutura Unity original e compatibilidade Android.
2. Preservar os sistemas neutros recuperáveis e suas relações com as cenas originais.
3. Evitar recriar mecânicas já presentes no código gerenciado quando elas puderem ser reaproveitadas.
4. Não exportar nem reconstruir conteúdo sexual explícito. A recuperação estrutural limita-se a sistemas neutros, sem exportação de payloads de assets explícitos.
5. Não declarar uma etapa concluída sem evidência verificável.

## Etapa 1 — Recuperar estrutura Unity neutra

- [x] Inspecionar integridade e estrutura da build Windows.
- [x] Identificar Unity 2022.1.23f1, assemblies, assets serializados e plugin nativo Windows.
- [x] Decompilar sistemas neutros de movimento, câmera, input, pausa e parada do tempo.
- [x] Identificar os PlayerInput e parte de seus callbacks serializados.
- [x] Mapear parcialmente Player, Main Camera, Focus, Watch e PauseCanvas.
- [x] Adicionar ferramenta de inspeção da hierarquia neutra com resolução de PPtr file-aware; ela lista apenas objetos com componentes neutros permitidos e seus ancestrais, sem exportar payloads de assets.
- [ ] Executar a nova inspeção da hierarquia neutra na build original.
- [ ] Determinar quais cenas neutras e dependências podem ser recuperadas sem reconstruir conteúdo explícito.
- [ ] Montar um projeto Unity editável mínimo com a estrutura neutra recuperada.

**Critério de saída:** estrutura neutra de cena e referências documentadas; projeto mínimo abre no Unity Editor sem erros fatais.

## Etapa 2 — Compatibilidade Android no Unity

- [ ] Confirmar disponibilidade de Unity Editor 2022.1.23f1 e Android Build Support em runner ou ambiente autorizado.
- [ ] Configurar SDK, NDK e JDK compatíveis.
- [ ] Auditar plugins nativos e chamadas específicas de Windows.
- [ ] Resolver o plugin Burst x86-64 por recompilação compatível ou substituição técnica do caminho dependente.
- [ ] Configurar ARM64 e backend de scripting compatível.
- [ ] Corrigir shaders, materiais e dependências que impeçam a inicialização Android.

**Critério de saída:** projeto Unity recuperado compila para Android ARM64 e inicia sem falha de carregamento de bibliotecas.

## Etapa 3 — Adaptar controles originais para toque

- [x] Analisar bindings de teclado, mouse e gamepad existentes.
- [x] Documentar mapeamento de joystick, câmera, pulo, interação, pausa e foco.
- [x] Recuperar semântica started/performed/canceled dos callbacks relevantes.
- [ ] Ligar controles touchscreen às ações e componentes originais recuperados.
- [ ] Preservar os estados e as restrições originais de pausa, foco e parada do tempo.

**Critério de saída:** sistemas neutros originais controláveis por touchscreen, sem depender de mouse ou teclado.

## Etapa 4 — Validação do port

- [ ] Gerar APK Android ARM64 do projeto Unity recuperado.
- [ ] Validar carregamento de cena, renderização, áudio e salvamento.
- [ ] Ajustar desempenho e estabilidade no Moto G54.
- [ ] Corrigir regressões encontradas.

**Critério de saída:** port Android jogável das partes neutras recuperadas, com limitações documentadas.

## Estado atual real

A build disponível é um player Unity compilado para Windows, não um projeto-fonte. O código gerenciado de alguns sistemas neutros foi recuperado, mas as cenas editáveis e as referências completas ainda não foram reconstruídas. O protótipo Godot já gerado não é o port e está pausado. Ainda não existe APK do jogo original.

A nova ferramenta `tools/inspect_neutral_scene_graph.py` foi adicionada ao workflow de inspeção para melhorar o mapeamento estrutural da cena, sem exportar arquivos de imagem, áudio ou malhas. Sua execução na build original ainda está pendente.
