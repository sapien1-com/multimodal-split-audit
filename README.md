# Multi-camera split audit

This synthetic check evaluates 800 metadata rows covering 4 camera views across each of 200 episodes. Under seed 22, holding out 160 rows by file produces 156 affected test views, and holding out 40 full episodes produces 0 affected test views. An affected test view has another camera view of the same episode in the training split.

Split leakage occurs whenever views from the same attempt appear in both training and test partitions. Every view row carries a distinct ID, so split pipelines must group records by batch ID and episode ID when episode numbers reset across batches.

| Seed 22 | Test views | Test episodes | Shared episodes | Affected test views |
|---|---:|---:|---:|---:|
| File selection | 160 | 119 | 118 | 156 |
| Whole episodes | 160 | 40 | 0 | 0 |

Run `python3.11 -B verify.py` before you regenerate any files. It performs a local integrity check of the checked-in files only.

## Reproduce offline

Python 3.11+ · standard library · [Synthetic views](views.csv) · [Results](findings.json)

```sh
python3.11 -B audit.py --demo
python3.11 -B -m unittest -v
python3.11 -B audit.py --csv views.csv --split episode_split
python3.11 -B audit.py --csv views.csv --split file_split
```

| Exit | Result |
|---|---|
| 0 | No overlap, or successful demo |
| 1 | Shared episodes detected, including the final command above |
| 2 | Invalid input |

## LeRobot or other camera manifests

| CSV column | Meaning |
|---|---|
| `view_id` | Optional, unique per row |
| `batch` | Scope of episode numbering |
| `episode_index` | Shared identifier across views |
| `camera` | One row per camera per episode |
| `split` | `train` or `test` |

```sh
python3.11 -B audit.py --csv views.csv --split episode_split --cameras left_high left_wrist right_high right_wrist
```

This fixture contains synthetic tabular metadata with no video files, external datasets, or production test splits. It does not measure view synchronization, session independence, or downstream model performance.

## 多机位数据切分

这份合成元数据共 800 行，对应 200 段采集记录、每段 4 个相机视角。在随机种子 22 下，按文件留出 160 行会导致 156 个测试视角在训练集中存在同一次尝试的其他相机视角，按完整记录留出 40 段则会产生 0 个受影响测试视角。跨批次重置编号时，切分流水线必须按批次号和尝试编号分组，避免多视角数据泄漏。

[机器人数据检查](https://sapien1.com/zh-Hans/insights/robotics-data-providers) · [LeRobot split normalization](https://sapien1.com/research/lerobot-split-normalization) · [Egocentric data](https://sapien1.com/egocentric-data)

[Python code · MIT](LICENSE) · [Original data and tables · CC BY 4.0](LICENSE-DATA.md) · [Citation](CITATION.cff)

[Provenance](provenance.json) · [SHA-256](SHA256SUMS) · [Verification](verify.py)
