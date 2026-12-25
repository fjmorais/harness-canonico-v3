# Referências Bootcamp Dark Factory (fora do canônico)

Estes HTML **não** fazem parte do repositório Agent Harness Canônico. Servem como
**referência visual e de voz** ao redigir roteiros. O pipeline oficial continua sendo
markdown → `scripts/build.py` → HTML single-file da skill.

| Artefato | Formato skill | Perfil | Uso |
|---|---|---|---|
| `guia-leitura-dia1-dark-factory.html` | `formato: guia` | `leitura-dark-factory` | Leitura contínua, Imagine / Por dentro / Na planta / Leve |
| `dia1-conceitos-implementações.html` | `formato: estudo` | `estudo-dark-factory` | Conceito + beats com prova na bancada |

## Onde costumam estar (exemplo local)

Ajuste o path ao clone do bootcamp na sua máquina:

```
bootcamp-dark-factory/src/dia1/guia-leitura-dia1-dark-factory.html
bootcamp-dark-factory/src/dia1/dia1-conceitos-implementações.html
```

No workspace do autor desta skill, paths absolutos de exemplo:

- `/DATALAKE/workspace/fabiano/bootcamp-dark-factory/src/dia1/guia-leitura-dia1-dark-factory.html`
- `/DATALAKE/workspace/fabiano/bootcamp-dark-factory/src/dia1/dia1-conceitos-implementações.html`

## Voz por formato

| Leia antes de escrever | Roteiro |
|---|---|
| [voz-guia-leitura-dia1.md](voz-guia-leitura-dia1.md) | Guia longo, master class, guia de capítulo |
| [voz-conceitos-implementacao-dia1.md](voz-conceitos-implementacao-dia1.md) | Estudo com beats e prova |
| [rubrica-narrativa.md](rubrica-narrativa.md) | Revisão humana (não roda no `--check`) |

## Master class no canônico (dogfood)

Roteiros: `sketch/harness-master-class/roteiros/*.md`  
HTML gerado: `sketch/harness-master-class/html/*.html`

```bash
python3 .cursor/skills/make-slide-bootcamp-style/scripts/build.py \
  sketch/harness-master-class/roteiros/01-orquestracao.md \
  -o sketch/harness-master-class/html/01-orquestracao.html --check
```

## Regra de ouro

**HTML de referência = olhar layout e ritmo.** **Roteiro markdown = fonte versionada.**
Nunca edite o CSS dentro do HTML gerado; mude `styles/` e regenere.
