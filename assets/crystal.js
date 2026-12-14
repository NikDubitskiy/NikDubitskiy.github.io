(() => {
  const root = document.querySelector('.crystal');
  const canvas = root.querySelector('canvas');
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  const spin = root.querySelector('.spin');
  const {sin, cos} = Math;
  let yaw = .63, pitch = .36, layered = false, visible = false, drag;
  let running = !matchMedia('(prefers-reduced-motion: reduce)').matches;
  let frame, last;
  const centres = [];
  for (const x of [-2,0,2]) for (const y of [-1,1])
    for (const z of [-2,0,2]) centres.push([x,y,z]);

  function draw() {
    const w = canvas.width, h = canvas.height, scale = Math.min(w,h)/10.2;
    ctx.clearRect(0,0,w,h);
    const objects = [], shared = new Set();
    function project([x,y,z]) {
      const d = z*cos(yaw)-x*sin(yaw);
      return [w/2+scale*(x*cos(yaw)+z*sin(yaw)),
              h/2+scale*(y*cos(pitch)-d*sin(pitch)),d*cos(pitch)+y*sin(pitch)];
    }
    function atom(p, ir) {
      const sr = ir === "Sr";
      const key = p.join();
      if (shared.has(key)) return;
      shared.add(key);
      const [x,y,depth] = project(p);
      objects.push({depth, paint() {
        const r = scale*(sr ? .235 : ir ? .19 : .105);
        const g = ctx.createRadialGradient(x-r*.35,y-r*.45,0,x,y,r);
        g.addColorStop(0, sr ? '#ebfff4' : ir ? '#a8daff' : '#ffe1b3');
        g.addColorStop(.55, sr ? '#56dcb0' : ir ? '#3885fa' : '#fb764c');
        g.addColorStop(1, sr ? '#107661' : ir ? '#173a88' : '#ac3018');
        ctx.fillStyle = g;
        ctx.beginPath(); ctx.arc(x,y,r,0,2*Math.PI); ctx.fill();
      }});
    }
    // Adjacent Ruddlesden–Popper sheets shift by half an in-plane cell.
    const positions = layered ? [-1.65,1.65] : [-1,1];
    for (const row of positions) {
      const offset = layered ? Math.sign(row)*.5 : 0;
      for (const x of [-3,-1,1,3]) for (const z of [-3,-1,1,3]) {
        for (const dy of [-1,1]) atom([x+offset,row+dy,z+offset],'Sr');
      }
    }
    for (const [cx,row,cz] of centres) {
      const offset = layered ? row*.5 : 0;
      const x = cx+offset, z = cz+offset;
      const y = row*(layered ? 1.65 : 1);
      atom([x,y,z],true);
      const axes = [0,1,2].map(i => [-1,1].map(sign => {
        const p = [x,y,z]; p[i] += sign; atom(p,false); return project(p);
      }));
      for (const a of axes[0]) for (const b of axes[1]) for (const c of axes[2]) {
        objects.push({depth:(a[2]+b[2]+c[2])/3, paint() {
          ctx.beginPath(); ctx.moveTo(a[0],a[1]); ctx.lineTo(b[0],b[1]);
          ctx.lineTo(c[0],c[1]); ctx.closePath();
          ctx.fillStyle = 'rgba(86,154,255,'+(b[1]<a[1]?.12:.045)+')';
          ctx.strokeStyle = '#84bcff69'; ctx.lineWidth = scale*.012;
          ctx.fill(); ctx.stroke();
        }});
      }
    }
    objects.sort((a,b)=>a.depth-b.depth).forEach(o=>o.paint());
  }
  function tick(now) {
    yaw += Math.min(now-last,50)*.00022; last = now;
    draw(); frame = requestAnimationFrame(tick);
  }
  function sync() {
    cancelAnimationFrame(frame);
    spin.textContent = running ? spin.dataset.stop : spin.dataset.start;
    if (visible && running && !document.hidden) {
      last = performance.now(); frame = requestAnimationFrame(tick);
    }
  }
  root.querySelectorAll('[hidden]').forEach(el=>el.hidden=false);
  const buttons = [...root.querySelectorAll('h3')].map((h,i)=>{
    const button = document.createElement('button');
    button.textContent = h.textContent; h.replaceChildren(button);
    button.setAttribute('aria-pressed',String(!i));
    button.onclick = () => {
      layered = Boolean(i); pitch = .19;
      buttons.forEach(b=>b.setAttribute('aria-pressed',String(b===button)));
      draw();
    };
    return button;
  });
  spin.onclick = () => { running = !running; sync(); };
  canvas.onpointerdown = e => {
    canvas.setPointerCapture(e.pointerId); drag = e;
    running = false; sync();
  };
  canvas.onpointermove = e => {
    if (drag?.pointerId !== e.pointerId) return;
    yaw += (e.clientX-drag.clientX)*.013;
    pitch = Math.max(-1.5,Math.min(1.5,pitch-(e.clientY-drag.clientY)*.012));
    drag = e; draw();
  };
  canvas.onlostpointercapture = () => drag = null;
  new ResizeObserver(()=>{
    const dpr = Math.min(devicePixelRatio,2);
    canvas.width = canvas.clientWidth*dpr; canvas.height = canvas.clientHeight*dpr; draw();
  }).observe(canvas);
  new IntersectionObserver(([entry])=>{visible=entry.isIntersecting; sync();}).observe(canvas);
  document.addEventListener('visibilitychange',sync);
  sync();
})();
