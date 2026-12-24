import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from aiohttp.test_utils import TestClient,TestServer
from bridge_http import create_app
from bridge_settings import Settings

class Catalog(unittest.IsolatedAsyncioTestCase):
    async def test_original_and_native_catalog_use_same_local_scene_set(self):
        with tempfile.TemporaryDirectory() as folder:
            base=Path(folder);assets=base/'mod_workspace/Animates_Data/StreamingAssets/aa/StandaloneWindows64';assets.mkdir(parents=True)
            names=['Yuki','Nixie','Ani','Bot','Jareth','Mika','Raccoon','Valentine']
            for name in names:(assets/(name.lower()+'_scenes_mock.bundle')).touch()
            app=create_app(Settings(base/'config.json'));client=TestClient(TestServer(app));await client.start_server()
            try:
                with patch('bridge_http.BASE',base):
                    original=await(await client.get('/api/characters?modelVersion=3.1.5')).json()
                    native=await(await client.get('/api/local/characters')).json()
                    self.assertEqual(original,native)
                    self.assertEqual({x['assetId'] for x in original['characters']},set(names))
                    (assets/'ani_scenes_mock.bundle').unlink()
                    missing=await(await client.get('/api/characters')).json()
                    self.assertEqual(len(missing['characters']),7)
                    self.assertNotIn('Ani',{x['assetId'] for x in missing['characters']})
            finally:await client.close()

    def test_readonly_inventory_confirms_eight_registered_scenes_and_dependencies(self):
        path=Path(__file__).resolve().parent.parent/'outputs/20261113/character-recovery/inventory.json'
        data=json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual(data['scene_count'],8)
        self.assertTrue(all(x['scene_bundle'] and set(x['platforms'])=={19} and not x['missing_scene_dependencies'] for x in data['scenes']))
        self.assertTrue(all(not x['missing_dependencies'] for x in data['bundles']))

if __name__=='__main__':unittest.main()
