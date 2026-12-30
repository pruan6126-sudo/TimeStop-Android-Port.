# Roteiro técnico do port Android

## Princípios

1. Trabalhar a partir da build original, não criar um jogo substituto.
2. Preservar recursos, identidade visual, cenas e mecânicas originais sempre que tecnicamente possível.
3. Alterar apenas o necessário para compatibilidade de plataforma, controles e estabilidade.
4. Não declarar uma etapa concluída sem artefato verificável ou teste correspondente.

## Etapa 1 — Recuperação do projeto

- [ ] Extrair e catalogar todos os assets e dados serializados.
- [ ] Decompilar `Assembly-CSharp.dll` e assemblies próprios.
- [ ] Identificar cenas, objetos, referências e dependências.
- [ ] Reconstruir um projeto Unity recuperável e documentar componentes que não possam ser restaurados automaticamente.

**Critério de saída:** projeto abre no Unity Editor sem erros fatais de importação; cenas e recursos originais estão associados e inventariados.

## Etapa 2 — Compatibilidade Android

- [ ] Preparar Unity 2022.1.23f1 com Android Build Support.
- [ ] Configurar SDK, NDK e JDK compatíveis.
- [ ] Auditar plugins nativos e chamadas específicas de Windows.
- [ ] Substituir/recompilar somente dependências incompatíveis.
- [ ] Configurar ARM64 e backend de scripting compatível.

**Critério de saída:** build Android de teste compila e inicia sem falha de carregamento de bibliotecas.

## Etapa 3 — Entrada por toque

- [ ] Mapear movimento para joystick virtual.
- [ ] Mapear câmera/olhar para arrasto na tela.
- [ ] Criar botões de toque para pulo, interação, pausa e ações de jogo.
- [ ] Ajustar escala e posicionamento para diferentes proporções de tela.
- [ ] Manter suporte a controles físicos se a Unity já os reconhecer.

**Critério de saída:** todas as ações essenciais podem ser executadas em touchscreen sem teclado ou mouse.

## Etapa 4 — Testes no dispositivo

- [ ] Instalar no Moto G54 (Dimensity 7020).
- [ ] Verificar inicialização, carregamento de cenas, áudio e renderização.
- [ ] Verificar memória, temperatura, estabilidade e FPS.
- [ ] Corrigir regressões sem alterar recursos visuais desnecessariamente.

**Critério de saída:** APK instala, abre, permite jogar e não apresenta falhas bloqueadoras no dispositivo-alvo.

## Etapa 5 — Distribuição

- [ ] Automatizar build com GitHub Actions, caso a licença e o ambiente Unity permitam.
- [ ] Publicar APK em GitHub Releases.
- [ ] Anexar notas de versão e limitações conhecidas.

## Estado atual

O trabalho ainda está na fase de recuperação/engenharia reversa da build. O repositório não contém ainda o projeto Unity recuperado nem um APK.
