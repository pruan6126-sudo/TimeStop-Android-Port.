# Inventário técnico da build original

## Fonte

- Arquivo analisado: `TimeStopWindows (1).zip`
- Tamanho compactado: 73.291.066 bytes
- Entradas no ZIP: 178
- Tamanho extraído observado: aproximadamente 200,7 MB

## Identificação

- Engine: Unity **2022.1.23f1**, confirmada em `TimeStop1_Data/globalgamemanagers`.
- Executável: `TimeStop1.exe`, PE32+ Windows x86-64.
- Código gerenciado: `Assembly-CSharp.dll` e `Assembly-CSharp-firstpass.dll`.
- Runtime incluído: Mono para Windows.
- Renderização: Universal Render Pipeline (URP).
- Entrada: Unity Input System.
- Assemblies gerenciados: 116 DLLs.

## Arquivos de cenas e recursos

A build contém dados serializados do player Unity, incluindo:

- `TimeStop1_Data/level0` e `level1`, com seus arquivos `.resS`.
- `globalgamemanagers` e `globalgamemanagers.assets`, com dados auxiliares.
- `resources.assets` e `resources.assets.resS`.
- `sharedassets0.assets`, `sharedassets1.assets` e respectivos arquivos de recursos.

Esses arquivos são dados serializados de uma build. Não foram encontrados arquivos-fonte `.unity`, prefabs editáveis, pasta `Assets/`, `ProjectSettings/` ou fontes C# originais.

## Plugin nativo

Foi encontrado:

- `TimeStop1_Data/Plugins/x86_64/lib_burst_generated.dll`

A inspeção de formato identificou esse arquivo como PE32+ Windows x86-64. Ele não é um binário Android ARM64. Caso o código executado dependa das funções Burst geradas, será necessário gerar uma variante compatível com Android usando as ferramentas adequadas da Unity/Burst, ou adaptar o caminho de execução afetado.

## Entrada e controles

Strings e metadados do assembly apontam para o Unity Input System e ações como:

- Move
- Look / MouseDelta
- Jump
- LMB / LMBHold
- RMB / RMBHold
- Interact
- Pause
- Throw

Isso permite planejar a camada de entrada por toque, mas a implementação depende da recuperação do código e da estrutura de cenas.

## Limitações do ambiente de análise usado

No ambiente de inspeção atual não foram encontrados:

- Unity Editor;
- Android Build Support;
- Android SDK/NDK;
- Gradle;
- ferramentas .NET de decompilação como ILSpy/ilspycmd ou monodis.

A instalação de pacotes adicionais também não foi possível por indisponibilidade de rede no ambiente.

## Conclusão

A build contém código gerenciado e recursos suficientes para iniciar um trabalho de recuperação, mas não é um projeto Unity pronto para exportação Android. Ainda é necessário recuperar/reconstruir o projeto, analisar o código e as cenas serializadas, resolver dependências nativas e compilar/testar em ARM64.

**Status:** inventário concluído; port não compilado.
