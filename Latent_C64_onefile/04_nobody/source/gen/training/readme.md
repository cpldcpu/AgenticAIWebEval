# How the network was trained

These are the scripts as they were used, in this order, in one working folder with a subfolder `data/`. They are not a finished tool.
It took about four hours of computing on two CPU cores, without a graphics card. PyTorch, NumPy and OpenCV are needed.

1. `teach.py out.npy seed count` (with `PICO_FACES` = a clone of [pico-faces](https://github.com/cpldcpu/pico-faces)): draws the training faces. 44,500 were
   used, so there are no photos of real people in the training set. The teacher itself was trained on FFHQ.
2. `mkdata.py`: 48 x 48 grey values, background faded to black, every face lit equally well.
3. `train.py name=f0 min=27`: decoder (`net.py`), encoder and critic with free weights.
4. `train.py ... per=7 kind=n q=1`: the size that fits, first with free weights, then with NF4 weights and 16 activation levels faded in (QAT).
5. `train.py ... load=... q0=0 kl=.006`: a healing pass, quantised from the start, with a tighter hold on the encoder. It costs 0.3 dB and removes the broken faces.
6. `export.py`: integers only, compared with the float network. `pick.py`: candidates for the story and the directions smile and female/male
   (least squares over the teacher's four classes). `freeze.py`: writes `network.npz`.

| 24 KB for the picture patches | weights in patches | PSNR after a short training |
|---|---|---|
| ternary, five in a byte | 123,000 | 19.9 dB |
| 2 bits, symmetric | 102,000 | 19.9 dB |
| NF4 with 4-bit activations | 53,000 | 20.6 dB |

NF4 with a product table is the idea of [BitNetMCU](https://github.com/cpldcpu/BitNetMCU). New here: the activation levels are uneven as well.
