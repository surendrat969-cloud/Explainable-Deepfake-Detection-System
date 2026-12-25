# Datasets — Verification & Licensing Notes

No datasets are bundled in this repository. Before training any model, verify access terms and academic licensing from the original sources:

1. **FaceForensics++ (FF++)**
   - Source: Technical University of Munich (academic request form required).
   - License: Non-commercial research use only; agree to official Terms of Use.
   - URL: https://github.com/ondyari/FaceForensics

2. **Deepfake Detection Challenge (DFDC)**
   - Source: Meta AI / Kaggle.
   - License: DFDC Competition Rules / research terms.
   - URL: https://www.kaggle.com/c/deepfake-detection-challenge/data

3. **Celeb-DF (v2)**
   - Source: University at Albany (request required for research).
   - License: Academic research use only.
   - URL: https://github.com/yuezunli/celeb-deepfakeforensics

4. **140k Real and Fake Faces / OpenFake / Diffusion-generated subsets (optional)**
   - Always check the individual Kaggle/HuggingFace dataset card license before use.

## Expected Directory Layout for Training (Phase 6)
```
ml/data/processed/
├── train/
│   ├── real/
│   └── fake/
├── val/
│   ├── real/
│   └── fake/
└── test/
    ├── real/
    └── fake/
```
Keep **subject/video-level splits** separate between train, validation, and test sets to prevent data leakage.
