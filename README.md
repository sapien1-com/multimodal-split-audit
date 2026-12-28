# Multi-camera split audit

This synthetic check evaluates 800 metadata rows covering 4 camera views across each of 200 episodes. Under seed 22, holding out 160 rows by file produces 156 affected test views, and holding out 40 full episodes produces 0 affected test views. An affected test view has another camera view of the same episode in the training split.

Split leakage occurs whenever views from the same attempt appear in both training and test partitions. Every view row carries a distinct ID, so split pipelines must group records by batch ID and episode ID when episode numbers reset across batches.

| Seed 22 | Test views | Test episodes | Shared episodes | Affected test views |
|---|---:|---:|---:|---:|
| File selection | 160 | 119 | 118 | 156 |
| Whole episodes | 160 | 40 | 0 | 0 |

Run `python3.11 -B verify.py` before you regenerate any files. It performs a local integrity check of the checked-in files only.

## 多机位数据切分

多路相机拍下同一次操作时，应把所有视角一起放进训练集或测试集。示例包含 200 次合成操作，每次有 4 路相机视角，随机种子为 22。在仓库根目录用 Python 3.11+ 运行下面的命令，全程离线。

```sh
python3.11 -B audit.py --csv views.csv --split episode_split
python3.11 -B audit.py --csv views.csv --split file_split
```

如果一个测试视角在训练集里还有同一次操作的其他视角，就计入 `affected_test_files`。两种划分各有 160 个测试视角。`episode_split` 的结果为 0，退出码为 0。`file_split` 的结果为 156，退出码为 1，这些重叠来自按文件随机抽样。不同批次的 `episode_index` 可能重复，跨批次时要用 `batch` 加 `episode_index` 才能准确识别同一次操作。

完整步骤见[中文实操](docs/zh-Hans.md)，也可以下载 [Jupyter Notebook](notebooks/camera-split.ipynb) 在本地 Jupyter 中运行。

赛百闻数据（Sapien1） · [为什么有 156 个测试视角受影响？](https://sapien1.com/zh-Hans/research/images-video-and-sensor-data-guide#哪些评估规则决定了模型排名) · [為什麼有 156 個測試視角受到影響？](https://sapien1.com/zh-Hant-TW/research/images-video-and-sensor-data-guide#決定哪些評估規則主導模型排名)

[机器人数据采购与采集规划](https://sapien1.com/zh-Hans/insights/robotics-data-providers) · [機器人資料採購與蒐集規劃](https://sapien1.com/zh-Hant-TW/insights/robotics-data-providers) · [Hugging Face · CSV](https://huggingface.co/datasets/sapien1-com/synthetic-multicamera-episodes)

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

[LeRobot split normalization](https://sapien1.com/research/lerobot-split-normalization) · [Egocentric data](https://sapien1.com/egocentric-data)

[Python code · MIT](LICENSE) · [Original data and tables · CC BY 4.0](LICENSE-DATA.md) · [Citation](CITATION.cff)

[Provenance](provenance.json) · [SHA-256](SHA256SUMS) · [Verification](verify.py)
