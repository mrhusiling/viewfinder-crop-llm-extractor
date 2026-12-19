[English](README.md) | [简体中文](README.zh-CN.md) | [العربية](README.ar.md)

# 取景框逆矩阵精准裁剪与视觉大模型结构化提取器

[![CI](https://github.com/mrhusiling/viewfinder-crop-llm-extractor/actions/workflows/ci.yml/badge.svg)](https://github.com/mrhusiling/viewfinder-crop-llm-extractor/actions/workflows/ci.yml)
[![Live Portfolio](https://img.shields.io/badge/在线作品集-mrhusiling.github.io-059669?style=flat-square)](https://mrhusiling.github.io)
[![NDA Privacy](https://img.shields.io/badge/Privacy-NDA_Masked_(**)-0B132B?style=flat-square)](https://github.com/mrhusiling)

> **将移动端/Web `FILL_CENTER` 取景框选区坐标精确反算回真实传感器原图（含 7% 最小 28px 弹性防裁断边距），自动纠正 EXIF 旋转并对接通用 Vision LLM 提取 JSON 写入 Excel。**

---

## 执行过程演示与成品预览

![Live Execution Demo](assets/demo.gif)

### 处理前后对比（Before 原始输入 → After 成品交付）

![Before and After Preview](assets/preview.png)

> **隐私脱敏说明**：演示图、日志与测试样本中的实体名、邮箱、域名及单号均已按规范使用 `**` 脱敏处理，仓库仅保留通用核心技术实现，不含任何硬编码密钥或真实业务端点。

---

## 适用客户与解决的业务痛点

| 目标客户群体 | 人工痛点 | 自动化收益 |
| :--- | :--- | :--- |
| **移动拍单与外勤采集团队** | 预览框 16:9 与相机传感器 4:3 比例不一致，直接按百分比裁剪会把边缘金额切掉 | 严格按照 `FILL_CENTER` 缩放与偏移逆投影还原物理像素，边缘零误切 |
| **视觉大模型接口开发团队** | 原图直传 4000px 消耗大量 Token 且延迟高 | 内置 `optimize_image_for_ai` 自动 EXIF 摆正并自适应缩放至 1600px JPEG |
| **财务与运营审核团队** | 模型返回常带 markdown 代码块或非标字段 | 正则剥离并强制结构化输出，自动生成 `$#,##0.00` 货币格式 `.xlsx` |

---

## 核心功能与处理流程

```mermaid
flowchart LR
    A["4:3 Camera Sensor + 9:16 UI Overlay"] --> B["FILL_CENTER Inverse Matrix + 7% Margin"]
    B --> C["EXIF Transpose + LANCZOS Max-1600px JPEG"]
    C --> D["Generic Vision LLM Endpoint (env LLM_API_KEY)"]
    D --> E["Strict JSON Fence Stripper + .xlsx / .csv"]
```

- **`FILL_CENTER` 严格逆矩阵投影**：完整处理 90°/270° 旋转宽高交换与居中裁剪偏移量。
- **7% 弹性安全扩边（最小 28px）**：防止贴边文字或小数点被一刀切。
- **零硬编码密钥设计**：全部读取 `LLM_API_KEY` / `LLM_BASE_URL` 环境变量，内置离线 Mock 方便 CI 验证。
- **成品 Excel + 防乱码 CSV**：带货币格式与冻结表头开箱可用。

---

## 核心代码片段

```python
scale = max(preview_width / float(rot_w), preview_height / float(rot_h))
offset_x = (rot_w * scale - preview_width) / 2.0
offset_y = (rot_h * scale - preview_height) / 2.0
raw_left = (norm_l * preview_width + offset_x) / scale
raw_right = (norm_r * preview_width + offset_x) / scale
```

---

## 快速运行与自动化测试

```bash
pip install -r requirements.txt
python vision_extractor.py --output-dir out
# 运行单元测试：
python -m unittest discover -s tests -v
```

---

## 需要定制自动化脚本？

欢迎通过 [mrhusiling.github.io](https://mrhusiling.github.io#estimator) 或发送邮件至 `mr.husiling@gmail.com` 提交 1–2 份样例（可脱敏），下单前先为您提供 **20 行免费预览结果**。
