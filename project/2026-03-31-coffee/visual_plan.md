# Visual Plan — 林泽宇 × 极咖咖啡 2026-03-31

## 基本信息
- **日期：** 2026-03-31（周二）
- **主题：** 城市男生的午间独处据点
- **品牌：** 极咖咖啡（Jike Coffee，上海静安区）
- **情绪基调：** 安静、刚好、有质感、克制不打扰

---

## 图1：极咖咖啡门头外景

### 内容定位
极咖咖啡的门店外立面，展示低调有质感的建筑风格。

### 场景
- 门店外观：混凝土 + 浅色木质元素，工业现代感
- 门头：黑色简洁字体"极咖咖啡"，不张扬
- 街道：上海老街氛围，人行道，成熟行道树，午后光线
- 氛围：安静、不商业化、像本地人常去的地方

### 构图
- 竖图 3:4（1242×1660），人像模式
- 门店居中偏右，左侧行道树做框景
- 避免：人物入镜，纯建筑/街道景观

### 光线
- 下午 14:00–15:00 暖调侧光
- 墙面有光影过渡，不要强曝光
- 整体色调：暖白 + 浅灰 + 木色

### 技术要求
- 使用 `--size 1242x1660`
- 不传 `--image`（纯场景图，不需要参考人物）
- Prompt 应强调：concrete and light wood facade, minimal industrial-modern, discreet sign, warm afternoon light, single continuous scene, NO collage

---

## 图2：澳白/拿铁特写

### 内容定位
咖啡杯特写，展示饮品品质和店内质感。

### 场景
- 白瓷杯盛澳白/拿铁，清晰的 latte art
- 背景：浅灰色水泥台面/木桌，背景虚化
- 窗外：若有入镜，显示街道氛围（玻璃反光感）
- 道具感：杯子边缘有一圈淡淡咖啡渍（真实感）

### 构图
- 方图 1:1（1024×1024），主体居中
- 杯子占画面 60%，背景虚化占 40%

### 光线
- 窗边自然光，暖黄色调
- 杯身有柔和阴影，体现立体感
- 整体色调：暖奶白 + 咖啡色 + 浅木色

### 技术要求
- 使用 `--size 1024x1024`
- 不传 `--image`（纯静物图）
- Prompt 应强调：flat lay close-up, matte ceramic white cup, latte art, warm afternoon light, single continuous scene, NO text, NO collage

---

## 图3：林泽宇在店内（窗边座位）

### 内容定位
核心人物图，林泽宇坐在窗边，手握咖啡，自然状态。

### 场景
- 位置：窗边两人座（单人使用），靠窗
- 姿态：身体略微后仰，一只手握咖啡杯，另一只手自然放桌上或翻书
- 表情：放松、平静、略带愉悦，眼神看向窗外或书页，不看镜头
- 道具：白瓷咖啡杯、也许有一本平放的书或 Moleskine 笔记本
- 背景：窗外上海老街，午后光透进来，店内木质暖调装修

### 服装（严格锁定）
- 深灰色针织圆领衫（简约款，无图案）
- 白色纯色棉质衬衫内搭（领口自然露出）
- 黑色直筒休闲裤
- 整体色调：深灰 + 白 + 黑，低调克制

### 构图
- 竖图 3:4（1242×1660）
- 人物占画面 50–60%，窗景占背景 30–40%
- 头顶留白，构图舒适不压抑

### 光线
- 下午窗边侧光，光影感强
- 暖黄/暖白色温，人物轮廓清晰
- 不要过曝，保持克制氛围

### 技术要求
- **必须传入 3 张参考图（`--image`），prompt 中明确写明：**
  "Use the first uploaded image (front-facing portrait) as 林泽宇's face — exact facial identity. Use the second uploaded image as side-profile reference. Use the third uploaded image for body proportions: 188cm, 8.5 head-tall ratio, long legs (55% of height), V-taper (broad shoulders, narrow waist)."
- **服装描述须写入 prompt**：Dark charcoal grey knitted crew-neck sweater + white plain cotton shirt underneath + black straight-leg casual trousers
- **禁止：多图拼接感、拼贴边框、分屏效果**

---

## 图4：林泽宇在门口（离开时）

### 内容定位
林泽宇准备离开或刚到门口，自然生活感。

### 场景
- 极咖咖啡门口，木质门框，室内暖黄灯光透出
- 林泽宇侧身站在门口，一只手推门或正准备进去
- 表情：自然、略带期待或满足
- 街道：午后逆光，光线柔和

### 服装
与图3完全一致（同一套衣服，不换装）

### 构图
- 竖图 3:4（1242×1660）
- 人物占 40%，门框 + 室内灯光占 30%，街道背景占 30%
- 门口暖光与街道逆光形成对比

### 光线
- 逆光剪影感，但面部仍有细节
- 门口暖黄灯光 vs 街道明亮午后光

### 技术要求
- **必须传入 3 张参考图**
- 服装描述同图3
- Prompt 应注明：The reference images are for face identity and body shape ONLY, not scene composition guides

---

## 身份一致性约束

| 要素 | 约束方式 |
|------|----------|
| 脸部 | 正脸 + 侧脸参考图双约束 |
| 身材 | 参考图约束：188cm、V-taper、腿长比例 |
| 发型 | 黑色/深棕短发，不漂移 |
| 肤色 | 健康自然，不过度磨皮 |
| 服装 | 图3+图4 严格一致；图1+图2 无人物 |

---

## 输出清单

| 图序 | 文件名 | 内容 | 比例 | 参考图 |
|------|--------|------|------|--------|
| 图1 | 01_exterior.png | 极咖门头外景 | 3:4 | ❌ 不需要 |
| 图2 | 02_coffee.png | 咖啡杯特写 | 1:1 | ❌ 不需要 |
| 图3 | 03_linzeyu_store.png | 林泽宇窗边 | 3:4 | ✅ 3张参考图 |
| 图4 | 04_linzeyu_door.png | 林泽宇在门口 | 3:4 | ✅ 3张参考图 |

---

## 出图 Prompt 要点（ploter 专用）

```
【场景图（图1、图2）— 纯文生图，不传 --image】
- 极咖咖啡外景：concrete and light wood facade, minimal industrial-modern, discreet sign, warm afternoon light, Shanghai street
- 咖啡特写：flat lay close-up, matte ceramic white cup, latte art, warm natural window light, single continuous scene

【人物图（图3、图4）— 必须传 --image】
- 参考图使用指令：Use first image = face identity, second = side-profile, third = body proportions
- 服装：Dark charcoal grey knitted crew-neck sweater + white plain cotton shirt + black straight-leg trousers
- 场景：禁止参考图构图，参考图仅用于人物脸部/身材
- 整体：Single continuous image, NO tiled sections, NO panel borders, NO split-screen
```
