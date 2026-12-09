"""Integrated demo runner; daily prices and pledge events use provisional CSV schemas."""
import argparse,json
from pathlib import Path
from datetime import date,timedelta,datetime,time
from dataclasses import asdict
from src.common.money import D
from src.data_loader.file_loader import FileLoader
from src.trading.order_manager import OrderManager
from src.settlement.state import BrokerageState
from src.risk.pledge_manager import pledge
from src.risk.square_off_engine import enforce_mtm

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--data',type=Path,default=Path('data'))
    parser.add_argument('--output',type=Path,default=Path('outputs/member2'))
    args=parser.parse_args()
    loader=FileLoader(args.data)
    orders=loader.orders()
    prices=loader.prices()
    groups=dict(loader.read('groups.csv','symbol group',lambda r:(r['symbol'],r['group'])))
    updates=loader.read('daily_prices.csv','date symbol close group',lambda r:(date.fromisoformat(r['date']),r['symbol'],D(r['close']),r['group']))
    events=loader.read('pledges.csv','timestamp client_id symbol quantity action',lambda r:(datetime.fromisoformat(r['timestamp']),r['client_id'],r['symbol'],int(r['quantity']),r['action']))
    state=BrokerageState(loader.clients(),loader.holdings(),loader.holidays(),prices,groups)
    manager=OrderManager(state,dict(prices))
    decisions=[]; notes=[]; reports=[]; event_results=[]
    days=[o.trading_date for o in orders]+[r[0] for r in updates]+[r[0].date() for r in events]
    day=min(days); end=max(days)
    while day<=end or state.pending:
        if day.weekday()<5 and day not in state.holidays:
            state.start_day(day)
        commands=[(o.timestamp,0,o) for o in orders if o.trading_date==day]+[(e[0],1,e) for e in events if e[0].date()==day]
        for ts,kind,item in sorted(commands,key=lambda x:(x[0],x[1])):
            if kind==0:
                if day.weekday()>=5 or day in state.holidays or ts.time()>=time(15,20) and item.product.value=='INTRADAY':
                    raise ValueError('Order outside supported session: '+item.order_id)
                decision,note=manager.process(item); decisions.append(asdict(decision))
                if note: notes.append(asdict(note))
                print(item.order_id,decision.status)
            else:
                _,c,s,q,a=item
                try:
                    if a not in ('PLEDGE','UNPLEDGE'): raise ValueError('Unknown pledge action')
                    pledge(state,day,c,s,q,a=='UNPLEDGE'); status='ACCEPTED'
                except ValueError as exc: status=str(exc)
                event_results.append(dict(timestamp=ts,status=status))
        for d,s,p,g in updates:
            if d==day:
                if p<=0 or g not in ('GROUP_A','GROUP_B','GROUP_C'): raise ValueError('Invalid daily price/group')
                state.closes[s]=p; state.groups[s]=g
        reports.append(state.end_day(day)); manager.prices=dict(state.closes)
        day+=timedelta(days=1)
    args.output.mkdir(parents=True,exist_ok=True)
    for name,records in [('order_decisions',decisions),('contract_notes',notes+[asdict(n) for n in state.auto_notes]),('daily_reports',reports),('pledge_results',event_results)]:
        (args.output/(name+'.json')).write_text(json.dumps(records,default=str,indent=2))
    print('Reports written to',args.output)
if __name__=='__main__': main()
