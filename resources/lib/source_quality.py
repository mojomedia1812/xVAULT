"""Resolution buckets from provider labels without resolving streams."""

RESOLUTIONS = ('4K', '1440p', '1080p', '720p', 'SD', 'unknown')
_LABELS = {'4k': '4K', 'uhd': '4K', '2160p': '4K', '2160': '4K', 'sd': 'SD'}
for _height in (1440, 1080, 720):
    _LABELS[str(_height)] = _LABELS[f'{_height}p'] = f'{_height}p'
for _height in (576, 540, 480, 360, 240):
    for _suffix in ('', 'p', 'i'):
        _LABELS[f'{_height}{_suffix}'] = 'SD'


def bucket(value, legacy=False):
    label = str(value or '').strip().lower()
    if legacy and label == 'hd':
        return '720p'
    return _LABELS.get(label, 'unknown')


def selection(get_setting):
    custom = get_setting('hosts.quality.custom') == 'true'
    if custom:
        return custom, tuple(resolution for resolution in RESOLUTIONS
                             if get_setting('hosts.quality.' + resolution.lower()) != 'false')

    cap = get_setting('hosts.quality') or '0'
    first = {'0': 0, '1': 1, '2': 2, '3': 3}.get(cap, 4)
    return custom, RESOLUTIONS[first:]
