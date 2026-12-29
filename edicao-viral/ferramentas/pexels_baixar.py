import sys,subprocess,itertools
def tenta(i):
    for res in ["hd_1080_1920","uhd_2160_4096","uhd_2160_3840","hd_1080_2048","hd_1920_1080","uhd_3840_2160","uhd_4096_2160","hd_2048_1080","hd_1280_720","hd_720_1280"]:
        for fps in [25,30,24,50,60]:
            u=f"https://videos.pexels.com/video-files/{i}/{i}-{res}_{fps}fps.mp4"
            c=subprocess.run(["curl","-s","-o","/dev/null","-I","-w","%{http_code}",u],capture_output=True,text=True).stdout
            if c=="200": return u
    return None
for i in sys.argv[1:]: print(i, tenta(i), flush=True)
