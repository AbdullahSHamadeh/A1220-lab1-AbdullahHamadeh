# Receipt Reader

[Abdullah Hamadeh](https://abdullahshamadeh.github.io/) · [Field validation](src/receipt_reader/fields.py) · [Tests](tests/test_reader.py) · [Original lab](https://github.com/AbdullahSHamadeh/A1220-lab1-AbdullahHamadeh/tree/5e132572072e53acbf21437e16956bbf10426516)

A Python command-line tool for extracting a date, vendor, total and category from receipt images. I started it as a lab exercise and revisited it in December to make the results easier to review.

If the total on a receipt looks like `1?5.00`, guessing a digit could turn it into several different amounts. The parser leaves it empty so someone can check the original.

## Try the example offline

Run this from the repository root with Python 3.10 or later. The demo uses two fictional model replies and the same parser as the image workflow. It needs no dependencies, API key or network connection.

```sh
make demo
make test
```

Without Make, use `PYTHONPATH=src python3 -m receipt_reader.main --demo` on macOS or Linux.

```json
{
  "sample-cafe.jpg": {
    "date": "2026-10-02",
    "amount": 28.5,
    "vendor": "Sample Cafe",
    "category": "Meals"
  },
  "faded.png": {
    "date": null,
    "amount": null,
    "vendor": "Example Stationery",
    "category": "Office Supplies"
  }
}
```

The first example converts `AED 28.50` to a number. The second has an unreadable amount and no date. Both remain `null`. A zero amount would remain zero.

## Read images with the API

This optional mode sends each eligible image to the OpenAI API and may incur charges. Use a dedicated folder with images you have permission to share. A file signature check cannot remove identifying details embedded in an image.

1. Create a local environment and install the dependency.

   ```sh
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

2. Configure `OPENAI_API_KEY` in the environment. Keep credentials and receipts out of version control.
3. Put the images in `receipts/`. After reviewing the folder, run the command below to upload them.

   ```sh
   PYTHONPATH=src python -m receipt_reader.main --send receipts
   ```

The original lab’s `make run` now runs the local demo. Only `--send` or `make send` invokes image extraction. Output goes to standard output.

## What the program checks

- [File selection](src/receipt_reader/file_io.py) skips hidden files, symlinks, subdirectories and files whose JPEG or PNG signature disagrees with the extension.
- [Extraction](src/receipt_reader/gpt.py) sends one image at a time with its media type and asks for four fields.
- [Validation](src/receipt_reader/fields.py) accepts decimal amounts with up to two fractional digits, optional thousands separators and an optional dollar sign, USD or AED prefix. It rejects ambiguous separators and unsupported categories.
- [The command line](src/receipt_reader/main.py) reports a malformed reply against its filename and continues with the remaining files.

The output does not retain the currency or validate the date against a calendar. Review the source image before using a result. The offline tests cover parsing and the client interface. They do not measure how accurately a model reads photographs.

The original January 2026 submission is preserved in Git history. I used AI coding tools for the December revision.
