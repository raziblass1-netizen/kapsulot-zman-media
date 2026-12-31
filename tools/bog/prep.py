"""One-time preparation: python prep.py HERO.jpg
Needs: ncnn, mediapipe, opencv, and in data/: realesrgan-x4plus.param/.bin, face.task, seg.tflite (public model files).
Writes data/hero4.png (4x picture), lm.npy (face landmarks), head.npz (head matte). The artwork stays out of git."""
import sys,os,numpy as np,cv2
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),"data/"); k=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)
def upscale(im,T=160,P=10):
    import ncnn
    im=im[...,::-1].astype(np.float32)/255.; net=ncnn.Net(); net.opt.num_threads=4; net.load_param(D+"realesrgan-x4plus.param"); net.load_model(D+"realesrgan-x4plus.bin"); H,W=im.shape[:2]; O=np.zeros((H*4,W*4,3),np.float32); pad=np.pad(im,((P,P+T),(P,P+T),(0,0)),"reflect")
    for y in range(0,H,T):
        for x in range(0,W,T):
            ex=net.create_extractor(); ex.input("data",ncnn.Mat(np.ascontiguousarray(pad[y:y+T+2*P,x:x+T+2*P].transpose(2,0,1))).clone()); r=np.array(ex.extract("output")[1]).transpose(1,2,0)[P*4:-P*4,P*4:-P*4]; h,w=min(T,H-y)*4,min(T,W-x)*4; O[y*4:y*4+h,x*4:x*4+w]=r[:h,:w]
    return (np.clip(O,0,1)*255+.5).astype(np.uint8)[...,::-1]
def head(im):                                                     # crop used by bog.py: x 180..680, y 150..650, doubled
    import mediapipe as mp
    from mediapipe.tasks import python as P; from mediapipe.tasks.python import vision as V
    big=cv2.resize(im[150:650,180:680],None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4); rgb=mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(big,cv2.COLOR_BGR2RGB).copy()); B=lambda n:P.BaseOptions(model_asset_path=D+n)
    s=V.ImageSegmenter.create_from_options(V.ImageSegmenterOptions(base_options=B("seg.tflite"),output_confidence_masks=True)).segment(rgb); c=np.stack([np.squeeze(m.numpy_view()) for m in s.confidence_masks],-1)
    f=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=B("face.task"),num_faces=1)).detect(rgb); H,W=big.shape[:2]; np.save(D+"lm.npy",np.array([[p.x*W,p.y*H] for p in f.face_landmarks[0]]))
    a=np.clip((c[...,1:4].sum(-1)-.35)/.4,0,1); m=(a>.5).astype(np.uint8); g=np.full((H,W),cv2.GC_BGD,np.uint8); g[cv2.dilate(m,k(7))>0]=cv2.GC_PR_BGD; g[m>0]=cv2.GC_PR_FGD; g[cv2.erode(m,k(6))>0]=cv2.GC_FGD
    cv2.grabCut(big,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); g=((g==1)|(g==3)).astype(np.uint8); g=np.maximum(cv2.erode(m,k(3)),np.minimum(g,cv2.dilate(m,k(5)))); g=cv2.morphologyEx(g,cv2.MORPH_OPEN,k(2)); al=np.clip(cv2.GaussianBlur(g.astype(np.float32),(0,0),1.6)*1.7-.6,0,1)
    mic=np.zeros((H,W),np.uint8); cv2.fillPoly(mic,[np.array([(408,690),(425,655),(450,632),(500,615),(600,640),(600,900),(400,900)])],1); np.savez(D+"head.npz",al=al,mic=mic)
if __name__=="__main__":
    im=cv2.imread(sys.argv[1]); head(im)
    if not os.path.exists(D+"hero4.png"): cv2.imwrite(D+"hero4.png",upscale(im))
