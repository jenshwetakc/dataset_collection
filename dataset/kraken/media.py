from pathlib import Path
import base64,mimetypes
from functools import lru_cache
@lru_cache(maxsize=16)
def images(root):
 p=Path(root)
 return tuple(sorted(f for f in p.rglob('*') if f.is_file() and f.suffix.lower() in {'.jpg','.jpeg','.png','.webp'})) if p.is_dir() else ()
def load_image(assets_dir=None,sample_index=0):
 if assets_dir is None:
  try:
   from social_media.common.media_generator import ASSETS_ROOT
   assets_dir=ASSETS_ROOT
  except ImportError:assets_dir=Path(__file__).resolve().parents[2]/'assets/kraken'
 found=images(str(Path(assets_dir)))
 if not found:return None
 p=found[sample_index%len(found)]
 return 'data:'+str(mimetypes.guess_type(p)[0] or 'image/jpeg')+';base64,'+base64.b64encode(p.read_bytes()).decode()
