# Model Folder

After training, this folder will contain:

```text
fake_job_model.joblib
```

Run:

```bash
python train_model.py
```

The Flask website can still run before training using a simple fallback rule-based detector, but the trained ML model gives the real project behavior.
