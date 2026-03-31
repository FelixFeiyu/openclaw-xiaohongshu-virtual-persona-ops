# Image Prompts — 林泽宇 × 极咖咖啡 2026-03-31

## Reference Images
| 用途 | 路径 |
|------|------|
| 正脸参考 | `<your-openclaw-repo-root>/character/figures/front-facing portrait.png` |
| 侧脸参考 | `<your-openclaw-repo-root>/character/figures/side-profile portrait.png` |
| 身材参考 | `<your-openclaw-repo-root>/character/figures/full-body image.png` |

---

## 图1：极咖咖啡门头外景（场景，纯文生图）
**文件：** `01_exterior.png` | **比例：** 3:4 竖图 | **尺寸参数：** `--size 1242x1660`

**Prompt：**
```
A full-body exterior shot of a minimalist coffee shop entrance in Shanghai. The store facade features raw concrete walls with a simple wooden door and discreet storefront signage. Warm afternoon sunlight casts soft shadows across the quiet side street. A few green trees provide dappled shade. The street is calm with no crowds, peaceful urban atmosphere. Warm afternoon light, restrained warm tones, slightly desaturated. Shot on full-frame camera, 35mm lens, f/4. Natural lighting, no harsh shadows. Architectural photography style, like a real urban documentation photo, not a social media check-in shot. No people in the frame. Warm white balance around 5600K.
```

**生成方式：** 纯文生图，无参考图

---

## 图2：澳白/拿铁特写（场景，纯文生图）
**文件：** `02_coffee.png` | **比例：** 1:1 方图 | **尺寸参数：** `--size 1024x1024`

**Prompt：**
```
Close-up detail shot of a white ceramic cup of flat white or latte on a raw wood table. Latte art visible in the foam. Beside the cup sits a pair of thin-framed glasses and a partially opened paperback book. Warm afternoon window light streams in from the left, creating a soft rim light on the cup and warm highlights on the wood grain. Slightly shallow depth of field, the coffee cup is sharp, background softly blurred. Warm white tones, cream and deep brown palette, restrained and natural. Shot on full-frame camera, 50mm macro lens, f/1.8. Real lifestyle photography, like a genuine photo taken at a favorite cafe. No over-styling, slightly imperfect arrangement. Warm white balance around 5300K.
```

**生成方式：** 纯文生图，无参考图

---

## 图3：林泽宇在店内窗边（人物，必须传参考图）
**文件：** `03_linzeyu_store.png` | **比例：** 3:4 竖图 | **尺寸参数：** `--size 1242x1660`

**Prompt：**
```
Use the first uploaded image as face identity reference. Use the second uploaded image as side-profile reference. Use the third uploaded image as body reference.

Generate a portrait of Lin Zeyu, a 27-year-old East Asian male with short black hair, sitting by the window inside a quiet cafe. He wears a dark charcoal grey knitted crew-neck sweater with a white plain cotton shirt underneath, and black straight-leg trousers. He holds a white ceramic coffee cup in one hand, the other hand resting naturally on the table. His expression is relaxed and slightly contemplative, not smiling, eyes looking out the window. He wears thin-framed glasses. The window beside him frames a view of green trees and soft afternoon light streaming in. Warm afternoon tones, golden sunlight from the side and behind, creating a soft rim light. Background shows a wooden bookshelf and the cafe interior with warm ambient lighting. Real candid lifestyle photography, full-frame camera, 50mm lens, f/1.8. Identity must match the reference images exactly — same facial features, skin tone, hair, and lean-fit proportions. Natural and understated, not overly polished.
```

**生成方式：** 必须传入 3 张参考图（正脸+侧脸+身材）

---

## 图4：林泽宇在门口/离开（人物，必须传参考图）
**文件：** `04_linzeyu_door.png` | **比例：** 3:4 竖图 | **尺寸参数：** `--size 1242x1660`

**Prompt：**
```
Use the first uploaded image as face identity reference. Use the second uploaded image as side-profile reference. Use the third uploaded image as body reference.

Generate a portrait of Lin Zeyu, a 27-year-old East Asian male with short black hair, standing at the entrance or just outside a quiet cafe. He wears a dark charcoal grey knitted crew-neck sweater with a white plain cotton shirt underneath, and black straight-leg trousers. He stands naturally by the wooden door, one hand lightly resting on the door frame, turning slightly for a brief look back without directly facing the camera. His expression is calm and understated, not posed. Thin-framed glasses on his face. Late afternoon warm sunlight from outside creates a soft backlight, with the cafe interior slightly darker behind him. Warm golden evening tones, soft rim lighting around his silhouette. Shot on full-frame camera, 35mm lens, f/2.0. Real candid moment, like a genuine photo of someone leaving their favorite spot. Identity must match the reference images exactly — same facial features, skin tone, hair, and lean-fit proportions.
```

**生成方式：** 必须传入 3 张参考图（正脸+侧脸+身材）

---

## 通用 Negative Prompt（所有图片）
```
over-saturated, heavy filters, watermark, logo, text, blurry, low quality, AI artifacts, extra fingers, deformed hands, over-retouched skin, plastic skin texture, fake HDR, web popular filter style, influencer pose, check-in style photo, 网红滤镜, 商业广告感, 过度精致, 摆拍感
```

---

## 服装约束（人物图）
- **颜色：** 深炭灰（charcoal grey）针织圆领毛衣 + 白色纯棉衬衫（领口微露）+ 黑色直筒西裤
- **整体：** 低饱和色系，无 Logo，无明显品牌感
- **与场景搭配：** 与极咖咖啡的克制调性一致
