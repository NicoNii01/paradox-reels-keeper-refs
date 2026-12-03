# Intro refinement with Hugging Face (Wan 2.2 image-to-video) - clip plan
Start images are green-screen poses in poses_greenscreen/ (raw GitHub URLs work as input). Each clip 3 s, steps 6. User downloads each mp4 and sends it back; Claude keys the green and blends it into the shot (shots/the_drop/).
Order (weakest part first):
1. PORTAL PULL: start keeper_side_leap_greenscreen.webp. Prompt: robot in trench coat and hat violently pulled toward the lower right by an unseen black hole, body stretching and spinning, arms and coat flailing, then shrinking away, flat green screen, 2D anime style, smooth motion.
2. JUMP: start walk/stand pose. Prompt: robot crouches then jumps forward off a ledge like a platformer hero, arms swinging, coat flaring, flat green screen.
3. CROUCH + STOP AT LEDGE: robot slows to a stop, glances down, leans forward and bends knees, flat green screen.
4. WALK: reuse the user's Wan walk clip (walking_animation_greenscreen.mp4) unless a better one is generated.
Notes: free ZeroGPU quota is about 5 minutes per day and resets about 24 h after first use (about 23:50 Suriname); a call returned "Too Many Requests" on 3 Dec 20:57 (quota not yet reset). HF PRO ($9/month) gives 40 min/day.
