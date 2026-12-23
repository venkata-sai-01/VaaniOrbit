from unittest.mock import patch,MagicMock
from types import SimpleNamespace
import coach
m=MagicMock()
screen=m.mss.return_value.__enter__.return_value
screen.monitors=[{},dict(width=16,height=16,left=0,top=0),dict(width=16,height=16,left=16,top=0)]
screen.grab.return_value=SimpleNamespace(size=(16,16),rgb=bytes(16*16*3))
with patch.dict('sys.modules',mss=m),patch('builtins.input',return_value='SHARE'),patch('time.sleep'),patch('assistant_core.ask',side_effect=[OSError(),dict(summary='OK',point=[])]) as ask:
    coach.observe(2,'help','gemma3:4b',3)
    assert screen.grab.call_count==3 and ask.call_count==2
    screen.grab.assert_called_with(screen.monitors[2])
    with patch('builtins.input',return_value='NO'):
        coach.observe(1,'help','gemma3:4b',2)
        assert screen.grab.call_count==3
print('Synthetic monitor selection, retry, diff and consent passed')
