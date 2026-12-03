"""Run work off the UI thread; render only on the Streamlit script thread."""
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from queue import SimpleQueue, Empty
from time import monotonic

def run_with_progress(st, work, initial):
    events=SimpleQueue(); start=monotonic(); label=initial; percent=0
    bar=st.progress(0,text=label); clock=st.empty()
    def report(done,total,message): events.put((done,total,message))
    def render():
        nonlocal label,percent
        while True:
            try: done,total,label=events.get_nowait()
            except Empty: break
            percent=max(percent,min(95,int(95*done/max(total,1))))
        bar.progress(percent,text=f'{percent}% — {label}')
        elapsed=int(monotonic()-start)
        clock.caption(f'Elapsed: {elapsed//60:02d}:{elapsed%60:02d}')
    with ThreadPoolExecutor(max_workers=1) as pool:
        future=pool.submit(work,report)
        try:
            while not future.done():
                render()
                try: future.result(timeout=.5)
                except TimeoutError: pass
            result=future.result(); render()
        except Exception:
            render(); bar.progress(percent,text='Stopped — processing error'); raise
    bar.progress(100,text='100% — Completed')
    return result
