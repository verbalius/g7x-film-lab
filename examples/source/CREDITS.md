# Example photograph credits

These source photographs support identical-input comparisons of all fifteen
looks. All are Canon PowerShot G7 X Mark III RAW files, developed neutrally
by `scripts/develop_examples.py` (LibRaw: camera white balance and colour
matrix, sRGB, no Picture Style), reduced to 1920 px on the longest edge and
saved as JPEG with an embedded sRGB profile and no metadata. The RAW files
are not distributed. Details and hashes: `research/example-sources.json`.

Some dark scenes are brightened before any look is applied, because LibRaw has
no equivalent of Canon's Auto Lighting Optimizer; the list below says by how
much. Both sides of each comparison get the same lift. A centre crop removes
the dark corners of the widest zoom setting.

The comparison ("Canon Standard") images in `examples/standard/` are the
same developments through a colour table fitted by `scripts/fit_standard.py`
to the camera's own Standard JPEG embedded in a DPReview G7 X Mark III studio
RAW (ISO 125). That RAW is not distributed; only the fitted table and its
SHA-256 are kept in `research/standard-baseline.json`.

## Own photographs

Taken by the repository owner; included here as look examples.

<!-- photos:start -->
- `img-9059.jpg`: Salvia and red flowers (colour comparison scene)
- `img-9367.jpg`: Street corner (brightened +0.5 EV, centre crop)
- `img-9554.jpg`: Boats on a calm bay (main comparison scene)
- `img-8982.jpg`: Exhibition hall at dusk
- `img-9417.jpg`: Geese by a pond (brightened +0.75 EV)
- `img-9549.jpg`: Fishing nets and floats
- `img-9557.jpg`: Dog on a tiled balcony (brightened +1.5 EV)
<!-- photos:end -->
