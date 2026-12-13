"""Optional diagnostic hook for the existing renderer; does not replace it.
Returned bounds are CSS pixels, not device pixels or normalized YOLO coordinates.
"""
async def extract_pointer_annotation(page):
    await page.evaluate("new Promise(requestAnimationFrame)")
    return await page.evaluate("""() => {
      const el = document.getElementById('synthetic_pointer');
      if (!el) return null;
      const r = el.getBoundingClientRect(), s = getComputedStyle(el);
      const x1=Math.max(0,r.left), y1=Math.max(0,r.top);
      const x2=Math.min(innerWidth,r.right), y2=Math.min(innerHeight,r.bottom);
      const skipped=!!el.closest('[data-annotation-skip="true"]');
      const visible=s.display!=='none' && s.visibility!=='hidden' && Number(s.opacity)>0 && !skipped && x2>x1 && y2>y1;
      const points=[[.5,.5],[.25,.25],[.75,.25],[.25,.75],[.75,.75]];
      const hits=points.map(([x,y]) => {
        const hit=document.elementFromPoint(x1+(x2-x1)*x,y1+(y2-y1)*y);
        return !!hit && (hit===el || el.contains(hit));
      });
      const visiblePoints=hits.filter(Boolean).length;
      return {class_name:'icon', semantic:'mouse_pointer', bbox_css:[x1,y1,x2,y2],
        visible, skipped, inside_popup:!!el.closest('[data-popup-root="true"]'),
        hit_test:visiblePoints>=2, visible_sample_points:visiblePoints, required_sample_points:2, sample_hits:hits,
        pointer_events:s.pointerEvents, viewport_css:[innerWidth,innerHeight],
        device_pixel_ratio:devicePixelRatio};
    }""")
