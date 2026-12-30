# Registro da segunda inspeção do ZIP

## Integridade e tamanho

- O arquivo recebido foi aberto novamente em `/mnt/data/TimeStopWindows (1).zip`.
- O teste de integridade do ZIP terminou sem apontar entrada corrompida.
- 178 entradas no total: 157 arquivos e 21 diretórios.
- Tamanho compactado: 73.291.066 bytes.
- Soma dos tamanhos descompactados declarados no ZIP: 200.667.832 bytes.

## Confirmações adicionais

### Configuração do player

`TimeStop1_Data/boot.config` contém:
- `gfx-enable-gfx-jobs=1`
- `gfx-enable-native-gfx-jobs=1`
- `wait-for-native-debugger=0`
- `hdr-display-enabled=0`

`TimeStop1_Data/app.info` identifica:
- Company: `DefaultCompany`
- Product: `TimeStop1`

### Inicialização e dependências

`RuntimeInitializeOnLoads.json` confirma inicialização do Unity Input System e componentes de runtime do URP, XR e Visual Scripting. `ScriptingAssemblies.json` lista os assemblies usados pelo player e inclui os assemblies próprios `Assembly-CSharp-firstpass.dll` e `Assembly-CSharp.dll`.

### Burst

Além da DLL nativa Windows x86-64, o ZIP inclui um arquivo de diagnóstico:
`TimeStop1_BurstDebugInformation_DoNotShip/Data/Plugins/x86_64/lib_burst_generated.txt`.

Isso é uma pista de diagnóstico útil para identificar o que foi gerado pelo Burst, mas não equivale ao código-fonte original nem fornece uma biblioteca Android pronta. O binário DLL presente continua sendo específico de Windows x86-64.

## Próxima análise técnica

A próxima etapa útil é executar uma ferramenta de recuperação de assets Unity sobre a build e inspecionar os assemblies C# com um decompilador .NET. As ferramentas necessárias não estão instaladas neste ambiente; portanto, não afirmo que cenas ou código já foram recuperados. A disponibilidade do arquivo ZIP está confirmada e não é necessário reenviá-lo novamente nesta sessão.
