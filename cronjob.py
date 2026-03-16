#!/usr/bin/env python3
"""cronjob - Crontab manager CLI."""
import subprocess, argparse, re, sys

def get_crontab():
    try:
        return subprocess.check_output(['crontab', '-l'], text=True, stderr=subprocess.DEVNULL)
    except: return ''

def set_crontab(content):
    p = subprocess.Popen(['crontab', '-'], stdin=subprocess.PIPE)
    p.communicate(content.encode())

def main():
    p = argparse.ArgumentParser(description='Crontab manager')
    sub = p.add_subparsers(dest='cmd')
    
    ls = sub.add_parser('list', help='List cron jobs')
    ad = sub.add_parser('add', help='Add cron job')
    ad.add_argument('schedule', help='Cron schedule (e.g. "*/5 * * * *")')
    ad.add_argument('command', nargs='+')
    ad.add_argument('-c', '--comment', help='Job comment/label')
    
    rm = sub.add_parser('remove', help='Remove job by number or pattern')
    rm.add_argument('target', help='Job number or pattern')
    
    en = sub.add_parser('enable', help='Enable disabled job')
    en.add_argument('number', type=int)
    
    di = sub.add_parser('disable', help='Disable job (comment out)')
    di.add_argument('number', type=int)
    
    bk = sub.add_parser('backup', help='Backup crontab')
    bk.add_argument('-o', '--output', default='crontab.bak')
    
    rs = sub.add_parser('restore', help='Restore from backup')
    rs.add_argument('file')
    
    args = p.parse_args()
    if not args.cmd: args.cmd = 'list'
    
    crontab = get_crontab()
    lines = crontab.split('\n') if crontab else []
    
    if args.cmd == 'list':
        jobs = [(i, l) for i, l in enumerate(lines) if l.strip() and not l.strip().startswith('#')]
        disabled = [(i, l) for i, l in enumerate(lines) if l.strip().startswith('#') and re.match(r'#\s*[\d\*]', l.strip())]
        if jobs:
            print("Active jobs:")
            for i, (idx, line) in enumerate(jobs, 1):
                print(f"  {i}. {line}")
        if disabled:
            print("\nDisabled:")
            for idx, line in disabled:
                print(f"     {line}")
        if not jobs and not disabled:
            print("No cron jobs.")
    
    elif args.cmd == 'add':
        cmd = ' '.join(args.command)
        entry = f"{args.schedule} {cmd}"
        if args.comment:
            lines.append(f"# {args.comment}")
        lines.append(entry)
        set_crontab('\n'.join(lines) + '\n')
        print(f"Added: {entry}")
    
    elif args.cmd == 'remove':
        try:
            num = int(args.target)
            jobs = [(i, l) for i, l in enumerate(lines) if l.strip() and not l.strip().startswith('#')]
            if 1 <= num <= len(jobs):
                idx = jobs[num-1][0]
                removed = lines.pop(idx)
                set_crontab('\n'.join(lines) + '\n')
                print(f"Removed: {removed}")
            else:
                print(f"Invalid job number (1-{len(jobs)})")
        except ValueError:
            new_lines = [l for l in lines if args.target not in l]
            removed = len(lines) - len(new_lines)
            set_crontab('\n'.join(new_lines) + '\n')
            print(f"Removed {removed} matching jobs")
    
    elif args.cmd == 'disable':
        jobs = [(i, l) for i, l in enumerate(lines) if l.strip() and not l.strip().startswith('#')]
        if 1 <= args.number <= len(jobs):
            idx = jobs[args.number-1][0]
            lines[idx] = '# ' + lines[idx]
            set_crontab('\n'.join(lines) + '\n')
            print(f"Disabled job {args.number}")
    
    elif args.cmd == 'enable':
        disabled = [(i, l) for i, l in enumerate(lines) if re.match(r'^\s*#\s*[\d\*]', l)]
        if 1 <= args.number <= len(disabled):
            idx = disabled[args.number-1][0]
            lines[idx] = re.sub(r'^\s*#\s*', '', lines[idx])
            set_crontab('\n'.join(lines) + '\n')
            print(f"Enabled")
    
    elif args.cmd == 'backup':
        with open(args.output, 'w') as f: f.write(crontab)
        print(f"Backed up to {args.output}")
    
    elif args.cmd == 'restore':
        with open(args.file) as f: content = f.read()
        set_crontab(content)
        print(f"Restored from {args.file}")

if __name__ == '__main__':
    main()
