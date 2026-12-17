# 产品渲染中英词库

先看影子与环境反射，再按部件描述材质。把“看得见的效果”与“建议如何重现”分栏写出。实拍、三维渲染和后期合成都能得到相似结果。没有工程文件时，不从成片断定软件、工艺或相机参数。

## 管线与引擎质感

以下为可选的美术方向，任一引擎都可实现多种风格。选一行，用具体光材关系补足名称。工具不识别引擎时直接用效果词。

| 方向 | 适合借用的视觉关系 | 可粘贴英文 |
|---|---|---|
| Octane | 玻璃瓶与金属盖同框，通透折射，受控亮斑 | Octane-style path-traced product shot, clear refraction, controlled specular highlights |
| Redshift | 深底硬件，长条反射刻画曲面与倒角 | Redshift-style studio lighting, sculpted strip reflections, crisp bevels |
| Arnold | 近景材质粗细可辨，强光平缓过渡 | Arnold-style physical shading, fine surface variation, smooth highlight roll-off |
| V-Ray | 家居日光透窗，漫反射回光带环境色 | V-Ray-style interior daylight, soft indirect bounce, grounded contact shadows |
| KeyShot | 白底工业产品，棚拍反射板显形，分件清楚 | KeyShot-style catalog shot, clean studio reflection cards, legible part boundaries |
| Blender Cycles | 桌面自然光，涂层与细纹层次分明 | Blender Cycles-style path tracing, layered PBR materials, soft window light |
| Unreal Engine 5 实时预览 | 场景氛围与产品互动，快速调整环境光和视角 | UE5 real-time lighting, dynamic global illumination, responsive reflections |
| Unreal Engine 5 Path Tracer | 同一环境的高质量静帧，渐进路径追踪，多次反弹 | UE5 Path Tracer still, progressive path tracing, multi-bounce illumination |

遇到“UE5 实时路径追踪”时，分别描述实时预览的构图与最终静帧的光照。实时光线追踪与渐进式 Path Tracer 是两种工作方式，参见 [Epic 渲染说明](https://dev.epicgames.com/documentation/en-us/unreal-engine/path-tracer-in-unreal-engine)。

## PBR 材质与表面工艺

先指明区域、底色和高光，再加纹理方向与尺度。无工艺依据时写“呈现……质感”，在英文工艺名后加 *appearance*。同材质跨屏固定基础色与纹理尺度。以下光学用词可对照 [Principled BSDF](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html)。

| 中文术语 | 英文提示片段 | 观察与控制 |
|---|---|---|
| 各向异性拉丝 | anisotropic brushed metal, fine parallel grain, elongated highlights | 区分直纹与同心圆纹。标出纹理走向，观察拉长高光随曲面变化，避免画成粗沟槽 |
| 阳极氧化铝 | satin anodized aluminum, fine matte metallic sheen | 细哑光与金属边缘亮带并存。只有颜色时也可能是喷涂 |
| PVD 镀膜 | PVD-coated metal, tinted specular reflections | 沿原件指定镀色和抛光程度。无证据时不加彩虹色、镀金或镜面效果 |
| 磨砂玻璃 | frosted glass, rough transmission, diffused silhouettes | 背后轮廓散开，边缘仍有厚度和反射。避免改成不透明白塑料 |
| 次表面散射 SSS | subtle subsurface scattering, soft light bleed at thin edges | 蜡质、乳霜或半透硅胶的薄边透光。控制范围，避免整件发光 |
| 微表面粗糙度 | microfacet roughness, broad soft highlights / tight glossy highlights | 固定光源时以反射锐度和高光宽度判断相对粗糙度。大灯也会拓宽亮带 |
| 织物绒毛 | fine fabric fuzz, grazing-angle sheen, visible weave | 让侧逆光照出纤维边缘，织纹尺度贴合实物，别把短绒画成长毛 |

## 布光、反射与色温

以相机为参照标方向。观察投影、最亮反射和暗面细节是否支持同一布光。先定主光，再决定是否需要补光、遮光或环境效果。

| 中文术语 | 英文词条 | 用法 |
|---|---|---|
| 大柔光箱、条形柔光箱 | large diffused softbox / strip softbox | 左前上方约 45° 的大面光柔化阴影，窄条灯给圆柱连续反射带 |
| 轮廓光、负补光 | rear rim light / black flag for negative fill | 后侧窄光分离深色背景，白物白底可用黑旗压出边缘，避免一圈白描边 |
| 菲涅尔反射 | Fresnel reflections at grazing angles | 玻璃等介质在掠射角处环境反射更显著。通过角度和反光板控制，不添加发光线 |
| 焦散 | restrained refractive caustics | 光穿过透明弧面后在承接面聚成亮纹。指定来源和落点，不跨越文案区 |
| 体积光 | soft volumetric light shafts, subtle haze | 仅在有雾或散射介质的场景使用，保住边缘对比与标识清晰度 |

冷暖与明暗分别描述。可用“中性主光、略冷弱补光、柔和反差 / neutral key, faint cool fill, low contrast”。需要数字时，可把 5500 K 主光、6500 K 补光、补光低约 1.5 档作为复现起点，注明白平衡假设。避免环境色污染产品固有色。玻璃反射与折射示例见 [Glass BSDF](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/glass.html)。

## 镜头与景深

以下为全画幅等效构图建议。先选拍摄距离和机位来控制透视，再定焦段取景。保持同一机位只改焦段时，视场变化，透视关系不变。可参照 [相机与移轴设置](https://docs.blender.org/manual/en/latest/render/cameras.html)。

| 目的 | 建议起点与双语词条 | 核对 |
|---|---|---|
| 环境叙事 | 35–50 mm，f/5.6，视平机位 / eye-level environmental shot | 主体离画框边缘留余量，避免近距离夸大前端 |
| 首屏形体 | 70–100 mm，f/8，前后清晰 / medium telephoto, deep focus | 退远取景，核对正侧面宽度比、按键与标识 |
| 工艺特写 | 90–105 mm，f/4，浅景深 / macro close-up, shallow depth of field | 指定焦点落在纹理或按键。跨面细节可用焦点堆栈 / focus stacking |
| 高大家电 | 相机调平再移轴校正 / level camera, vertical lens shift, parallel verticals | 保留竖线平行，避免梯形收缩。需要改变焦平面时才用倾角 / tilt |

## 从观察到可用词条

例如，参考图中左上有长方形亮带，阴影向右后延伸，右边缘偏亮。可提出左前条形柔光箱与右后弱轮廓光的复现方案。若自有原图证实是纵向拉丝外壳，可直接拼接以下片段。

- 中文　纵向细拉丝金属，克制的各向异性高光，左前上方条形柔光箱，右后微弱轮廓光，中性白平衡，85 mm、f/8，焦点落在正面按键。
- English　Finely brushed metal with vertical grain, restrained anisotropic highlights, elevated front-left strip softbox, faint rear-right rim light, neutral white balance, 85 mm at f/8, focus on the front button.
