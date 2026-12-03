"""Cria um ZIP reproduzível com os 650 arquivos individuais de execução."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

root = Path(__file__).resolve().parents[1]
out = root/'results/pnad'
files = sorted((out/'blocos').glob('*.csv')) + sorted((out/'individual').glob('*.csv'))
assert len(files)==650
dest = out/'ensaios.zip'
with ZipFile(dest.with_suffix('.tmp'),'w',compression=ZIP_DEFLATED) as z:
    for file in files:
        info = ZipInfo(file.relative_to(out).as_posix(),date_time=(2023,12,31,0,0,0))
        info.external_attr = 0o644 << 16
        z.writestr(info,file.read_bytes(),compress_type=ZIP_DEFLATED)
dest.with_suffix('.tmp').replace(dest)
with ZipFile(dest) as z:
    assert z.testzip() is None
