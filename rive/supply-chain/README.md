# Supply chain animation

Source for the animation on the home page (`src/SupplyChain.js`). Edit `scene.rml`, then, with the
[Rive CLI](https://rive.app/cli) installed:

```bash
rive rive/supply-chain                      # live preview
rive rive/supply-chain --verify             # check it compiles
rive login                                  # once, needed to export
rive rive/supply-chain --publish --output-dir=../../public/rive
```

The last command writes `public/rive/supply-chain.riv`, which the app loads. Until that file exists,
and for visitors who prefer reduced motion, the app shows `public/rive/supply-chain-poster.png`.

`fonts/Inter-subset.ttf` is a basic Latin subset of [Inter](https://github.com/rsms/inter),
Copyright 2016 The Inter Project Authors, licensed under the SIL Open Font License 1.1
(https://openfontlicense.org).
