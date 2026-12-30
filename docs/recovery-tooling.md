# Plano de recuperação técnica da build Unity

Este documento descreve uma rota de trabalho para recuperar um projeto utilizável a partir de uma build Windows. Ele não presume que a recuperação automática será completa.

## O que existe na origem

- Player Unity para Windows x64, versão identificada como **2022.1.23f1**.
- Assemblies C# compilados em `TimeStop1_Data/Managed`.
- Dados serializados de assets e cenas (`.assets`, `.resS`, `.resource`).
- Plugin Burst nativo Windows x64 em `TimeStop1_Data/Plugins/x86_64`.
- O ZIP não inclui o projeto-fonte Unity convencional (`Assets/`, `ProjectSettings/`, cenas editáveis e scripts-fonte).

## Ferramentas e função

| Ferramenta | Uso | Limite |
|---|---|---|
| AssetRipper | Tentar reconstruir hierarquia de assets, cenas e recursos a partir da build | Saída pode exigir correção manual; nem todo dado serializado é recuperável |
| UnityPy | Inspecionar e exportar tipos de assets suportados | Não substitui o Editor e não reconstrói automaticamente um projeto completo |
| ILSpy | Inspecionar assemblies gerenciados e recuperar estrutura/código C# legível | Não recupera código-fonte original, comentários ou nomes locais perdidos |
| Unity Editor 2022.1.23f1 | Abrir, corrigir e validar o projeto recuperado | Precisa dos módulos Android adequados para compilar |
| Android Build Support (SDK/NDK/OpenJDK) | Gerar pacote Android | As versões devem ser as compatíveis com a versão do Editor instalada |

## Sequência proposta

1. Preservar o ZIP original e trabalhar sempre numa cópia.
2. Inventariar assemblies, plugins, assets e referências de plataforma.
3. Fazer uma primeira passagem de recuperação com AssetRipper, mantendo logs e a estrutura exportada.
4. Abrir o resultado no Editor Unity correspondente; registrar erros de importação, scripts ausentes e referências quebradas.
5. Inspecionar assemblies gerenciados com ILSpy para identificar dependências e comportamentos de plataforma necessários à compatibilidade.
6. Auditar cada plugin nativo. O binário Burst Windows x64 não pode ser carregado como biblioteca Android ARM64; deve ser recompilado a partir de fontes compatíveis ou o caminho dependente dele precisa ser removido/substituído de forma tecnicamente válida.
7. Só depois de o projeto abrir de forma consistente, configurar Android/ARM64 e testar uma build mínima.
8. Adaptar controles touchscreen preservando o sistema de input existente sempre que possível.

## Verificações que não podem ser puladas

- Confirmar que as cenas recuperadas carregam e que suas referências estão resolvidas.
- Confirmar que shaders e materiais têm equivalentes compatíveis com o pipeline de renderização do projeto.
- Verificar dependências nativas, chamadas Win32 e caminhos de arquivos específicos de Windows.
- Verificar o sistema de input e o comportamento de pause/foco em Android.
- Fazer testes no dispositivo real; uma compilação bem-sucedida não comprova que o jogo funciona.

## Limites e segurança do escopo

A recuperação de uma build não garante a restauração integral do projeto original. Este port deve se concentrar na compatibilidade técnica da plataforma e nas partes de jogo não explícitas. Não serão adicionados, reconstruídos ou expostos conteúdos sexuais explícitos.

## Estado

**Não iniciado no Editor:** a build foi inventariada, mas o ambiente desta sessão não tem Unity Editor/Android Build Support nem as ferramentas de recuperação instaladas. Portanto, ainda não existe projeto Android compilável ou APK verificável.
