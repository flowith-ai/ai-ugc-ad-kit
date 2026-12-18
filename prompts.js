// The six prompts behind the BENCHMILK ad, read from the Flowith canvas cards that made it.
const PROMPTS = [
 {
  "zh": "首帧 · 训练段",
  "en": "Frame 1 · the set",
  "dzh": "人物设定图 + 健身房场景图做参考，出一张手机架在哑铃架上的竖屏照片。之后用一句改图把表情改成平静专注。",
  "den": "Board + gym as references, one vertical phone photo from the dumbbell rack. A one-line edit then made his face calm and focused.",
  "model": "Nano Banana 2.1",
  "prompt": "Image 1 is the man (his character reference sheet). Image 2 is the place and the exact camera position.\n\nMake one vertical 9:16 phone photo: the same man from image 1, in the same empty gym from image 2, seen from the same camera position (a phone propped on the dumbbell rack at chest height, two worn black dumbbells blurred in the immediate foreground at the bottom of the picture).\n\nHe stands about two metres in front of the camera, between the flat bench and the silver power tower, facing the lens, framed from mid-thigh up with some space above his head. He is doing heavy standing alternating dumbbell curls on a hard last rep: a worn black hex dumbbell with chipped paint in each hand, his right arm curled all the way up with the biceps fully squeezed and the veins popping, his left arm hanging straight down holding the other dumbbell. Elbows pinned to his sides, jaw clenched, eyes locked on the lens.\n\nThe muscle pump is the point of the picture: massive, swollen, blood-pumped biceps, forearms and shoulders, thick veins standing out on his arms, skin flushed from the effort.\n\nHe is the same man as in image 1, strikingly handsome, exactly the same face: bleached ash-blonde textured hair pushed up and back off his forehead with dark roots and short tapered sides, thick straight dark eyebrows, a thin pale scar through the outer tail of his left eyebrow, one small dark mole just below his left eye, clean-shaven, one silver hoop in his left ear. The same huge, extremely muscular physique: massive rounded shoulders, thick chest, big veined arms, deep abs. Shirtless, loose black nylon shorts with faint chalk handprints. He has just finished a set: sweat at his hairline and on his chest and shoulders catching the fluorescent light (sweat, not oil, matte skin with pores), slightly flushed, pumped forearms, chalk on his hands. Natural hands with five fingers each.\n\nCool overhead fluorescent light with a faint green cast and uneven exposure. Ordinary phone camera look: slightly wide lens, a little noise in the shadows, not cinematic. The mirror on the left shows only the empty gym. No phone or camera anywhere, including in the mirror. No other people. The dumbbells have no lettering or logos. No logos and no text anywhere."
 },
 {
  "zh": "视频 · 训练段 5 秒",
  "en": "Video · the set, 5 s",
  "dzh": "从首帧出视频：三下慢而标准的交替弯举，最后看一眼镜头。",
  "den": "From the first frame: three slow, strict curls, then one look into the lens.",
  "model": "Muse",
  "prompt": "The shirtless man starts his next set: three slow, strict alternating dumbbell curls with perfect form, elbows fixed at his sides, his eyes calmly on the working arm, face relaxed and composed, lips gently closed, breathing slowly and evenly. After the third curl he glances into the lens for a moment and gives one small, calm nod, then looks back down at his arm.\nThe phone camera is propped on the dumbbell rack and stays completely still: one continuous shot, no cuts. Keep his face, hair, body and the gym exactly as in the first frame. Ordinary phone video, natural real-time motion.\nSound heard: his slow, even breathing, the faint clink of the dumbbells, the low hum of fluorescent tubes, the faint echo of an empty gym at night. He does not speak. No grunting."
 },
 {
  "zh": "视频 · 训练段接拍 10 秒",
  "en": "Video · the set continued, 10 s",
  "dzh": "用上一段的最后一帧接着拍，所以整段看起来是一镜到底。",
  "den": "Starts from the last frame of the clip before, so the shot reads as one take.",
  "model": "Muse",
  "prompt": "The shirtless man continues his set with calm, total control: two more slow, strict alternating dumbbell curls, elbows fixed, eyes on the working arm, face relaxed and composed, lips gently closed, breathing slowly and evenly. Then he lowers both dumbbells under control and sets them down gently on the rubber floor beside his feet, stands up straight, and looks into the lens with a calm, steady expression and one small, polite nod.\nThe phone camera is propped on the dumbbell rack and stays completely still: one continuous shot, no cuts. Keep his face, hair, body and the gym exactly as in the first frame. Ordinary phone video, natural real-time motion.\nSound heard: his slow, even breathing, the faint clink of the dumbbells, the soft knock of the dumbbells set down on the rubber floor, the low hum of fluorescent tubes, the faint echo of an empty gym at night. He does not speak. No grunting."
 },
 {
  "zh": "首帧 · 奶昔段",
  "en": "Frame 2 · the shake",
  "dzh": "人物设定图 + 健身房 + 产品图三张参考，坐在卧推凳上，产品桶标签朝镜头。",
  "den": "Board + gym + product as references: on the bench, tub label facing the lens.",
  "model": "Nano Banana 2.1",
  "prompt": "Image 1 is the man (his character reference sheet). Image 2 is the gym. Image 3 is the product: the BENCHMILK tub and shaker.\n\nMake one vertical 9:16 phone photo, taken by a phone propped on the dumbbell rack at his eye level while he sits on the flat bench pulled right up to the rack, about one metre from the lens. The same empty gym from image 2 is behind him: the silver power tower, the mirror wall at the left edge, the yellow mop bucket in the far right corner, fluorescent tubes overhead.\n\nFramed from the waist up, a little closer. He holds the closed black BENCHMILK shaker with the orange cap upright in his right hand at chest height, about to shake it hard, grinning into the lens with his eyebrows raised.\n\nThe BENCHMILK tub from image 3 stands upright on the bench beside his right thigh with its label facing the camera, exactly as in image 3: the cream-white 5 LB tub with the orange screw lid, the huge black \"BENCHMILK\" wordmark, \"WHEY PROTEIN\" under it, the orange \"VANILLA MALT\" band and the black \"25 g PROTEIN\" badge.\n\nHe is the same man as in image 1, strikingly handsome, exactly the same face: bleached ash-blonde textured hair pushed up and back off his forehead with dark roots and short tapered sides, thick straight dark eyebrows, a thin pale scar through the outer tail of his left eyebrow, one small dark mole just below his left eye, clean-shaven, one silver hoop in his left ear. The same huge, extremely muscular physique: massive rounded shoulders, thick chest, big veined arms, deep abs. Shirtless, loose black nylon shorts with faint chalk handprints. He has just finished a set: sweat at his hairline and on his chest and shoulders catching the fluorescent light (sweat, not oil, matte skin with pores), slightly flushed, pumped forearms, chalk on his hands. Natural hands with five fingers each.\n\nCool overhead fluorescent light with a faint green cast, uneven exposure, a little noise. Ordinary phone camera look at eye level, slightly wide lens, framing a little crooked, not cinematic, not a fashion photo. Two worn black dumbbells with chipped paint sit on the rack in the bottom-right foreground, slightly out of focus because they are very close to the lens; they never cover his face, hands or the product. No phone or camera visible anywhere, including in the mirror. No other people. Only one shaker in the picture. No logos and no text anywhere except the BENCHMILK packaging."
 },
 {
  "zh": "视频 · 奶昔段 10 秒",
  "en": "Video · the shake, 10 s",
  "dzh": "摇六下，打开吸嘴，慢慢喝一大口。",
  "den": "Six shakes, flip the spout, one long slow drink.",
  "model": "Muse",
  "prompt": "Seated on the gym bench, the shirtless man holds the black shaker bottle, already filled. He closes his mouth, settles into a calm, natural expression and gives the shaker six firm shakes. He flips open the orange spout and takes a long, slow drink, then lowers the bottle and pauses for a moment with a quiet, satisfied, closed-mouth expression. The BENCHMILK tub stays on the bench beside him.\nThe phone camera is propped on the dumbbell rack and stays completely still: one continuous shot, no cuts. Keep his face, hair, body, the BENCHMILK tub, the shaker and the gym exactly as in the first frame. Ordinary phone video, natural real-time motion.\nSound heard: the shaker rattling, the spout clicking open, him swallowing, the low hum of fluorescent tubes, the faint echo of an empty gym at night. He does not speak."
 },
 {
  "zh": "视频 · 奶昔段接拍 5 秒",
  "en": "Video · the shake continued, 5 s",
  "dzh": "接上一段最后一帧：靠回去，看镜头，点一下头。",
  "den": "From the last frame: lean back, look into the lens, one small nod.",
  "model": "Muse",
  "prompt": "Seated on the gym bench, the shirtless man rests the black shaker bottle on his knee, keeps holding it, leans back slightly and takes one slow, relaxed breath. Then he looks into the lens with a calm, natural, satisfied expression and gives one small nod. His mouth stays closed. He does not touch the BENCHMILK tub: it stays exactly where it is on the bench beside him, label facing the camera, for the whole video.\nThe phone camera is propped on the dumbbell rack and stays completely still: one continuous shot, no cuts. Keep his face, hair, body, the BENCHMILK tub, the shaker and the gym exactly as in the first frame. Ordinary phone video, natural real-time motion.\nSound heard: his slow breathing, the low hum of fluorescent tubes, the faint echo of an empty gym at night. He does not speak."
 }
];
