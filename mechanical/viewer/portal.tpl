<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fenrir 机械模型总入口</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#eef2f4;color:#182737;font:15px system-ui,-apple-system,"Noto Sans CJK SC",sans-serif}main{max-width:1120px;margin:0 auto;padding:48px 28px 70px}header{padding:12px 0 34px;border-bottom:1px solid #ccd6dc}b{color:#bc490c;letter-spacing:3px}h1{font-size:42px;line-height:1.1;margin:12px 0 8px}header p{color:#607482;margin:0;line-height:1.7}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px;margin-top:26px}.card{display:flex;flex-direction:column;min-height:190px;padding:22px;border:1px solid #d8e0e5;border-radius:12px;background:#fff;box-shadow:0 5px 18px #1827370d}.card.primary{border-color:#e87532;box-shadow:0 8px 24px #e8753220}.tag{font-size:12px;color:#bc490c;letter-spacing:1.5px;font-weight:700}.card h2{font-size:21px;margin:10px 0 8px}.card p{color:#607482;line-height:1.65;margin:0 0 18px}.open{display:inline-block;align-self:flex-start;margin-top:auto;padding:10px 13px;border-radius:7px;background:#213448;color:#fff;text-decoration:none}.open:hover{background:#bc490c}.meta{margin-top:28px;padding:18px 20px;border-radius:10px;background:#fff;color:#607482;line-height:1.8}.meta code{color:#182737}small{display:block;margin-top:28px;color:#71818b}@media(max-width:600px){main{padding:28px 16px}h1{font-size:31px}}
.missing{margin-top:auto;color:#8a431d;background:#fff3df;border-radius:7px;padding:10px 13px;font-size:14px}
</style>
<main>
<header><b>FENRIR / MECHANICAL MODEL HUB</b><h1>机械模型总入口</h1><p>从这里进入总体布局、原厂 HX-08LCM、安装评审、左前腿爆炸图和 Fenrir V2 快照。无需逐个打开子目录。</p></header>
<section class="grid">
<article class="card primary"><span class="tag">01 / DEFAULT LAYOUT</span><h2>总体布局与硬件包络</h2><p>参数化舵机、电池、主控、轮端电机、相机、8×8 深度 ToF 和五种姿态。</p><a class="open" href="layout.html">打开总体布局</a></article>
<article class="card"><span class="tag">02 / OEM SERVO REPLACEMENT</span><h2>原厂 HX-08LCM 舵机替换</h2><p>仅将当前结构中的简化舵机替换为用户提供的原厂 HX-08LCM STEP，机身和轮腿仍是 Fenrir 当前结构。</p><a class="open" href="hx-oem/index.html">打开原厂舵机替换模型</a></article>
<article class="card primary"><span class="tag">03 / INSTALLATION REVIEW</span><h2>HX-08LCM 19 轴可制造安装评审</h2><p>19 台原厂舵机（15 关节 + 4 轮驱）、双侧平板车架、闭孔固定座、WonderDuck 精细外设与行程限制。</p><a class="open" href="hx-fit/index.html">打开安装评审</a></article>
<article class="card primary"><span class="tag">04 / EXPLODED VIEW</span><h2>左前腿爆炸图</h2><p>单独展开左前腿，查看舵机、连杆、膝接口、轮端和候选螺丝规格。</p><a class="open" href="hx-fit/index.html#explode">打开左前腿爆炸图</a></article>
<article class="card primary"><span class="tag">05 / V3 QDD MECHA</span><h2>Fenrir V3 · 16轴准直驱机甲轮足</h2><p>全车统一 16× 宇树 GO-M8010-6（原厂 STEP）+ As2-W 7英寸充气越野胎（Ø178×50 内嵌轮驱）、零假件全受力空间三角桁架、S 形镂空双剪铝板腿与实时联动四连杆六角花篮机构。</p><a class="open" href="v3/index.html">打开 V3 机甲 3D 草模</a></article>
<article class="card"><span class="tag">06 / ARCHIVE</span><h2>Fenrir V2 快照</h2><p>保留的旧版离线网页和静态模型，仅用于回看 V2，不代表当前布局。</p><a class="open" href="../fenrir/Fenrir.html">打开 V2 快照</a></article>
</section>
<div class="meta"><strong>生成全部预览</strong><br>Windows 下双击 <code>mechanical\preview.cmd</code>。Linux 和 macOS 在仓库根目录运行 <code>.venv/bin/python mechanical/src/previews.py</code>。<br>每次构建都会检查入口文件。手动移动或删除网页后，可运行 <code>previews.py --check</code> 重新检查并刷新此页。</div>
<small>网页是布局和结构评审工具，不是加工放行图纸；带 Candidate 的螺丝规格必须以实物螺纹、有效长度和装配试验复核。</small>
</main>
</html>
