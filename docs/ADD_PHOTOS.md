# Adding example photos

## Add photos

1. Copy your `IMG_1234.CR3` files into `examples/source`.
2. In Terminal, from the project folder, run:

   ```sh
   .venv/bin/python scripts/update_photos.py
   ```

3. Open `index.html` to check the page.

The script develops each new photo, renders it in every look, and updates the
website and the photo credits. It ends with `Done` when
everything passed its checks.

## Name them

New photos get a placeholder title such as "Photo 9549". To change it, edit
`examples/photos.json` and run the same command again. Each photo is one line:

```json
{"raw": "IMG_9549.CR3", "title": "Fishing nets and floats", "role": "gallery", "brighten": 0, "crop": 1.0}
```

| Setting | What it does |
| --- | --- |
| `title` | The name shown on the page. |
| `brighten` | Makes a dark photo lighter before the looks are applied, in stops: `0.5` is a little, `1.5` is a lot. The script suggests a value for dark, backlit photos. |
| `crop` | `1.0` keeps the whole photo. `0.72` keeps the centre, which removes the dark corners at the widest zoom. The script sets this itself. |
| `role` | `main` opens first on the page and `colour` comes second. Use each once; all others are `gallery`. |

The order of the lines is the order on the page, after the main and colour
photos.

## Remove a photo

Delete both its files from `examples/source`, the `.CR3` and the `.jpg`
(`IMG_9549.CR3` and `img-9549.jpg`), then run the command again. If you delete
only the CR3, the photo stays on the page.

## Publish

The public page changes only after you commit and push:

```sh
git add -A
git commit -m "Update example photos"
git push
```

Git ignores the RAW files, so they are never uploaded. The JPEGs carry no
camera, date or location data.

## If a photo is skipped

The script says why:

- **The name is not like `IMG_1234`.** Sample files from other people are left
  out on purpose. Rename the file if it is yours.
- **It was taken with another camera.** The examples are G7 X Mark III only.
- **It cannot be read.** Copy the file from the camera again.
