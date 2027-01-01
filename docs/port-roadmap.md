# Roteiro técnico do port Android

## Princípios

1. Trabalhar a partir da build original e de um projeto Unity recuperável, sem prometer conversão direta do executável Windows.
2. Preservar os sistemas neutros que puderem ser recuperados e validados.
3. Alterar o mínimo necessário para compatibilidade de plataforma e controles.
4. Não declarar uma etapa concluída sem artefato verificável ou teste correspondente.

## Etapa 1 — Recuperação do projeto

- [x] Inspecionar estrutura e integridade da build Windows.
- [x] Inventariar assemblies gerenciados, tipos e recursos serializados.
- [x] Decompilar sistemas neutros selecionados.
- [x] Mapear parcialmente objetos neutros de jogador/câmera nas cenas.
- [ ] Recuperar recursos e cenas em um projeto Unity editável.
- [ ] Validar referências serializadas, componentes e dependências no Editor.

**Critério de saída:** projeto abre no Unity Editor sem erros fatais; cenas e recursos neutros estão associados e inventariados.

## Etapa 2 — Compatibilidade Android

- [ ] Preparar Unity 2022.1.23f1 com Android Build Support.
- [ ] Configurar SDK, NDK e JDK compatíveis.
- [ ] Auditar plugins nativos e chamadas específicas de Windows.
- [ ] Substituir/recompilar somente dependências incompatíveis.
- [ ] Configurar ARM64 e backend de scripting compatível.

**Critério de saída:** build Android de teste compila e inicia sem falha de carregamento de bibliotecas.

## Etapa 3 — Entrada por toque

- [x] Analisar bindings de teclado, mouse e gamepad existentes.
- [x] Documentar o mapeamento de joystick virtual, câmera e botões.
- [x] Adicionar scaffold C# para bindings de gamepad virtual.
- [ ] Compilar o scaffold no Unity Editor e confirmar integração com Zenject.
- [ ] Adicionar OnScreenStick/OnScreenButton à HUD.
- [ ] Ajustar escala, safe areas e proporções de tela.
- [ ] Validar multi-touch e cancelamento de toque.

**Critério de saída:** todas as ações neutras essenciais podem ser executadas em touchscreen sem teclado ou mouse.

## Etapa 4 — Testes no dispositivo

- [ ] Instalar no Moto G54 (Dimensity 7020).
- [ ] Verificar inicialização, carregamento de cenas, áudio e renderização.
- [ ] Verificar memória, temperatura, estabilidade e FPS.
- [ ] Corrigir regressões sem alterar recursos visuais desnecessariamente.

**Critério de saída:** APK instala, abre, permite jogar e não apresenta falhas bloqueadoras no dispositivo-alvo.

## Etapa 5 — Distribuição

- [ ] Automatizar build com GitHub Actions, caso o ambiente e os direitos de uso permitam.
- [ ] Publicar APK em GitHub Releases.
- [ ] Anexar notas de versão e limitações conhecidas.

## Estado atual

A análise técnica e o mapeamento inicial de entrada mobile estão documentados. O repositório ainda não contém um projeto Unity recuperado e validado, nem APK. O helper C# é um scaffold ainda não compilado.
