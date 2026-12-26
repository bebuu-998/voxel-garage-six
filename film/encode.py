from turntable import *
import csv
target=OUT/'Six-Blue-Coupes.mp4'
staging=DIR/'turntable.rendering.mp4'
def main():
    render=prep()
    args=[imageio_ffmpeg.get_ffmpeg_exe(),'-nostdin','-loglevel','error','-y','-f','rawvideo','-s:v',f'{W}x{H}','-pix_fmt','rgba','-r',str(FPS),'-i','pipe:0','-an','-vf','vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-color_range','tv','-c:v','libx264','-profile:v','high','-level','5.0','-preset','veryfast','-crf','15','-threads','7','-g','120','-maxrate','28M','-bufsize','56M','-movflags','+faststart','-metadata','title=Voxel Garage | Six blue coupes',str(staging)]
    enc=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,bufsize=1024*1024*12)
    before=time.monotonic()
    try:
        with (DIR/'cameras.csv').open('w',newline='') as f:
            writer=csv.writer(f)
            writer.writerow(['frame','seconds','yaw','elevation','scale','center_y'])
            for frame in range(N):
                t=frame/FPS
                pixels=render(t)
                assert len(pixels)==W*H*4
                if frame==0:
                    still(pixels).save(OUT/'Six-Blue-Coupes.png',compress_level=4)
                if frame in (90,270,450,630):
                    still(pixels).save(DIR/f'final-{frame}.png',compress_level=1)
                enc.stdin.write(pixels)
                writer.writerow([frame,t,*motion(t)])
                if frame%120==0:
                    elapsed=round(time.monotonic()-before,1)
                    print(f'{frame}/{N} frames, {elapsed:.1f}s',flush=True)
    finally:
        enc.stdin.close()
        code=enc.wait()
    if code:raise RuntimeError(code)
    assert staging.stat().st_size>1000000; staging.replace(target)
    print(f'Completed {N} frames in {time.monotonic()-before:.1f}s, {target.stat().st_size} bytes',flush=True)
if __name__=='__main__': main()
