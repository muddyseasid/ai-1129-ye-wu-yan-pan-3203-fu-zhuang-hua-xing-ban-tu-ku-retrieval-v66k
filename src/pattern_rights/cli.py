import argparse
import json
from pathlib import Path
import sys

from .exports import evidence_json, outcomes_jsonl, shortlist_csv
from .pipeline import cases, execute, replay
from .schedule_pipeline import schedule_cases, schedule_execute, schedule_replay
from .work_order import MODULES, PROJECT

SCHEDULE_CASES = ('normal', 'edge', 'empty')


def parser():
    root = argparse.ArgumentParser(description=PROJECT)
    commands = root.add_subparsers(dest='command', required=True)
    commands.add_parser('cases', help='列出内置业务单据')
    commands.add_parser('modules', help='列出业务子包')
    again = commands.add_parser('replay', help='复盘业务单据')
    again.add_argument('case', choices=('normal', 'edge', 'empty'))
    again.add_argument('--query', help='改写样例查询')
    again.add_argument('--limit', type=int, default=30)
    stage = commands.add_parser('inspect', help='检查处理阶段')
    stage.add_argument('module', choices=MODULES)
    stage.add_argument('--case', choices=('normal', 'edge', 'empty'), default='normal')
    request = commands.add_parser('run', help='执行本地 JSON 单据，- 表示标准输入')
    request.add_argument('file')
    export = commands.add_parser('export', help='导出候选或来源证据')
    export.add_argument('case', choices=('normal', 'edge', 'empty'))
    export.add_argument('--format', choices=('csv', 'json', 'jsonl'), default='json')
    commands.add_parser('schedule-cases', help='列出同季打样排程批次')
    plan = commands.add_parser('schedule', help='回放同季打样排程批次')
    plan.add_argument('case', choices=SCHEDULE_CASES)
    schedule_run_cmd = commands.add_parser('schedule-run', help='执行本地排程批次 JSON，- 表示标准输入')
    schedule_run_cmd.add_argument('file')
    return root


def main(argv=None):
    interface = parser()
    arguments = interface.parse_args(argv)
    match arguments.command:
        case 'cases':
            output = {key: row['name'] for key, row in cases().items()}
        case 'modules':
            output = MODULES
        case 'inspect':
            output = replay(arguments.case, through=arguments.module)['stages'][arguments.module]
        case 'replay':
            output = replay(arguments.case, arguments.query, limit=arguments.limit)
        case 'run':
            raw = sys.stdin.read() if arguments.file == '-' else Path(arguments.file).read_text(encoding='utf-8')
            output = execute(json.loads(raw))
        case 'export':
            formats = {'csv': shortlist_csv, 'json': evidence_json, 'jsonl': outcomes_jsonl}
            sys.stdout.write(formats[arguments.format](replay(arguments.case)))
            return
        case 'schedule-cases':
            output = {key: row['name'] for key, row in schedule_cases().items()}
        case 'schedule':
            output = schedule_replay(arguments.case)
        case 'schedule-run':
            raw = sys.stdin.read() if arguments.file == '-' else Path(arguments.file).read_text(encoding='utf-8')
            output = schedule_execute(json.loads(raw))
    print(json.dumps(output, ensure_ascii=False, allow_nan=False, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (KeyError, ValueError, TypeError, OSError) as error:
        sys.stderr.write(str(error) + '\n')
        sys.exit(2)
