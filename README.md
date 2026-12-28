A fork of X8J's Content-Aware-Scale python script i've made for me and whoever needs it.
https://github.com/X8J/Content-Aware-Scale

CAS_boh 2.0 released! The Sound Update 🎧
- Sound is now included on the output file as a default via AAC codec on FFMPEG, passthrough is optional but it disables the next big inclusion. --no-audio for no sound, but, why though? --audio-codec (aac,copy) defaults to aac
- Vibrato effect added as an option not only to sound but to video too, although only the horizontal axis (no plans for vertical as of the moment, although it woudnt be very hard, probably. --audio-vib and --video-vib respectivelly to add these effects. (audio vibrato disabled with --audio-codec=copy)
- Lots of optimizations that to be fair dont make a lot of difference to time, but it does save memory and now i can say it's working optimally, as best as CPU encoding can do, at least.
    - Tasks are now working asyncronously, so as soon as a batch of frames is done by the thread, it picks up another batch without waiting for the other batches to finish.
    - The first frame was being processes twice needlessly, not it's worked on only once for both needs, picking up the output resolution, then moving this frame to the beginning.
    - As a default it uses as many cpu threads you have minus one, so it saturates your cpu but still have wiggle room to use your pc without too much slowdown. You can pick that with --workers(threads to use) --batch(amount                of frames per thread) -- This doesnt save a lot of time but it does save a lot of memory due to the reduced batch size, so use it with care.
    - Frame sync. Before, i was getting only an INT from the frame rate of the video, we're getting the exact framerate, ex: 29 can now be 29,97 if needed. Specially important now that we have sound. Before it would desync     
    very fast.
    Overall better error treatment with messages and more info.

OLD STUFF:
Changes in 1.0:
- Added progress bar via tqdm
- Changed working threads from 32 to as many CPU threads as the user's PC has.
- Cleaned some text so it works in a cleaner way.

To do:
+ Add audio and possibly worble it via FFMPEG. (Implemented in 2.0)
+ Check viability of GPU processing via OpenCL

Original Description:
--------------------------------------------------------------------------------------------------
# Content Aware Scale
A alternative to using a photoshop script to do content aware scale using python seam carving.

Before & After
![alt text](https://github.com/X8J/py-content-aware-scale/blob/main/before%20and%20after.png?raw=true)

# What is content aware scale?
"Content Aware Scaling was first introduced in Photoshop CS4 and is used to resize an image while preserving the proportions of important image elements. Normal scaling affects all pixels uniformly when resizing an image but content aware scale attempts to only alter pixels that have little visual content"

This script allows content aware scale to be applied frame by frame over a video, without a need for photoshop.

To add
+ Loading bar (added in this fork)
+ Optimize
+ UI or integration to After Effects

# Usage 

python content_aware_scale.py input_video.mp4 output_scaled_video.mp4 --scale_x 0.5 --scale_y 0.5



--------------------------------------------------------------------------------------------------