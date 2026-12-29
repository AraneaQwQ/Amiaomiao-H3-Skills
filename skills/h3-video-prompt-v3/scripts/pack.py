"""Validate a staged H3 collection and write a new, verified Director ZIP."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import tempfile
import zipfile

KINDS = {
    'Picture': (9, 'png jpg jpeg jfif tif tiff webp bmp gif'),
    'Audio': (3, 'wav mp3 flac oga ogg m4a aac opus'),
    'Video': (3, 'mp4 webm mov mkv avi m4v'),
}
FIELDS = 'subject_definitions summary retention_analysis detailed_description overall_soundscape non_diegetic_music'.split()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def safe(p):
    require(not p.is_symlink() and not getattr(os.path, 'isjunction', lambda x: False)(p)
            and not (getattr(p.lstat(), 'st_file_attributes', 0) & 1024), f'不接受链接或重解析点 {p.name}')
    require(not re.search(r'[<>:"/\\|?*\x00-\x1f]', p.name)
            and not p.name.startswith('.') and not p.name.endswith((' ', '.'))
            and not re.match(r'(?i)^(con|aux|prn|nul|com[1-9]|lpt[1-9])(?:\.|$)',p.name),
            f'请使用跨平台安全名称 {p.name}')


def digest(stream):
    h = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024*1024), b''):
        h.update(chunk)
    return h.digest()


def inspect_clip(folder, base):
    files = {}
    slots = {k:{} for k in KINDS}
    hashes = {}
    prompt = None
    for p in folder.iterdir():
        safe(p)
        require(p.is_file() and p.stat().st_size > 0, f'{p.name} 必须是非空普通文件，请平铺素材')
        if p.name == 'prompt.txt':
            require(p.stat().st_size <= 80003, '提示词文件超过 80003 字节')
            prompt = p.read_text('utf-8-sig')
            require(prompt.strip() and len(prompt)<=20000 and '\x00' not in prompt, '提示词为空、含空字符或超过 20000 字')
            files[p.name] = prompt.encode('utf8')
            continue
        kind = next((k for k, (_,ext) in KINDS.items() if p.suffix.lower()[1:] in ext.split()), None)
        m = re.fullmatch(r'([0-9]{1,2})(?:[_ -].+)?', p.stem)
        require(kind and m, f'检查格式、编号或多余文件 {p.name}')
        i = int(m[1])
        require(1 <= i <= KINDS[kind][0] and i not in slots[kind], f'{kind} 重号或超过限制 {i}')
        with p.open('rb') as src:
            h = digest(src)
        require(h not in hashes, f'同段文件重复 {p.name} 与 {hashes.get(h)}，请合并槽位后核对提示词')
        hashes[h] = p.name
        name = f'{i:02d}_{kind}{p.suffix.lower()}'
        slots[kind][i] = name
        files[name] = (p,h)
    require(prompt is not None,'缺少 prompt.txt')
    if not base:
        keys = re.findall(r'(?m)^\s*('+'|'.join(FIELDS)+r')\s*[:：]',prompt)
        require(keys == FIELDS,'请检查六个字段是否齐全且顺序正确，基础模式使用 --base')
    require('```' not in prompt, '请移除 Markdown 代码围栏')
    for token in re.findall(r'<\s*(?:picture|audio|video)\b[^>]*>',prompt,re.I):
        require(re.fullmatch(r'<(Picture|Audio|Video) [1-9]>',token),f'非标准槽位 {token}')
    for k, mapping in slots.items():
        nums = set(mapping)
        require(nums == set(range(1,len(mapping)+1)), f'{k} 必须从 01 连号')
        used = {int(x) for x in re.findall('<'+k+r' ([0-9]+)>',prompt)}
        if not base or used:
            require(used == nums, f'{k} 提示词引用 {sorted(used)}，实际文件 {sorted(nums)}')
    return files, slots


def collect(root, base):
    safe(root)
    require(root.is_dir(),'请选择合集目录')
    rows = {}
    for d in root.iterdir():
        safe(d)
        m = re.fullmatch(r'C([0-9]+)_([0-9]+(?:\.[0-9]+)?)s_(.+)',d.name)
        require(d.is_dir() and m and len(d.name.encode('utf-16-le'))<=200, f'根目录仅放 C01_8s_段名 等段落目录，检查 {d.name}')
        i = int(m[1])
        require(i>0 and i not in rows and 0<float(m[2])<float('inf'), f'检查重复段号或时长 {d.name}')
        rows[i] = d
    require(rows,'没有找到段落')
    files = {}
    notes = ['# 导演台导入说明','','解压后拖入整个合集文件夹，建议新建段落。目录名中的秒数只用于提示，请核对时长、接续、音轨、常驻素材和裁切。覆盖导入可能保留旧引用。','']
    for i,d in sorted(rows.items()):
        try:
            data,slots = inspect_clip(d,base)
        except ValueError as err:
            raise ValueError(f'{d.name} / {err}') from err
        notes.append('## '+d.name)
        for k,items in slots.items():
            for j,n in sorted(items.items()):
                notes.append(f'- {k} {j} → {n}')
        notes.append('')
        for n,v in data.items():
            files[d.name+'/'+n] = v
    files['导入说明.md']='\n'.join(notes).encode()
    return files,len(rows)


def pack(files,target):
    require(target.suffix.lower()=='.zip' and not target.exists(),'输出必须是新的 .zip 文件')
    expected = {}
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        path=Path(tmp)/'package.zip'
        with zipfile.ZipFile(path,'w') as z:
            for n,item in files.items():
                name='H3合集/'+n
                if isinstance(item,bytes):
                    expected[name]=hashlib.sha256(item).digest()
                    z.writestr(name,item)
                else:
                    p,expected[name]=item
                    safe(p)
                    z.write(p,name)
        with zipfile.ZipFile(path) as z:
            require(z.namelist()==list(expected),'压缩包目录不符')
            for name,h in expected.items():
                with z.open(name) as stream:
                    require(digest(stream)==h,f'文件校验失败 {name}')
        with path.open('rb') as src,target.open('xb') as dst:
            shutil.copyfileobj(src,dst,1024*1024)
        with path.open('rb') as src,target.open('rb') as dst:
            require(digest(src)==digest(dst),'输出复制校验失败')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--out',type=Path,help='不传时只检查')
    parser.add_argument('--base',action='store_true',help='基础模式，跳过六字段检查，允许隐式参考')
    args=parser.parse_args()
    try:
        files,n=collect(args.folder,args.base)
        if args.out:
            require(args.folder.resolve() not in args.out.resolve().parents,'请把 ZIP 输出到合集目录外')
            pack(files,args.out)
        print(f'{n} 段，{len(files)-1} 个段内文件。',args.out or '仅校验，未写入 ZIP')
    except (ValueError,OSError,zipfile.BadZipFile) as err:
        parser.error(str(err))
