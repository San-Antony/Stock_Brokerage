from dataclasses import replace
from src.common.money import D
from src.common.enums import Product, Side
from src.models.client import Client
from src.trading.client_manager import ClientManager
from src.settlement.ledger_manager import Ledger
from src.settlement.settlement_engine import settle
from src.settlement.interest_engine import interest
from src.risk.collateral_engine import collateral_value
from src.risk.mtm_engine import losses
from src.risk.square_off_engine import enforce_mtm, close_position
from src.reports.report_generator import report

class BrokerageState(ClientManager):
    def __init__(self, clients, holdings, holidays, closes, groups):
        super().__init__(clients,holdings)
        self.ledger=Ledger(clients)
        self.holidays=set(holidays)
        self.closes=dict(closes)
        self.groups=dict(groups)
        self.pending=[]
        self.positions=[]
        self.auto_notes=[]
        self.reports={}
        self.previous_negative={}

    def raw_collateral(self, client):
        return sum((collateral_value(h,self.closes[h.symbol],self.groups[h.symbol]) for h in self.holdings.values() if h.client_id==client and h.pledged),D(0))

    def reserved(self, client):
        allocations=[a for o,n,a in self.pending+self.positions if o.client_id==client]
        return sum((a.cash for a in allocations),D(0)),sum((a.collateral for a in allocations),D(0))

    def usable_proceeds(self,client):
        return sum((n.trade_value*D('.8') for o,n,a in self.pending if o.client_id==client and o.side==Side.SELL),D(0))

    def client(self, client_id):
        cash,col=self.reserved(client_id)
        loss=losses([p for p in self.positions if p[0].client_id==client_id],self.closes)
        return Client(client_id,max(D(0),self.ledger.balances[client_id]+self.usable_proceeds(client_id)-cash-loss),max(D(0),self.raw_collateral(client_id)-col))

    def holding(self, client_id, symbol):
        h=super().holding(client_id,symbol)
        return h

    def commit(self, order, allocation, note):
        self.ledger.post(order.trading_date,order.client_id,-note.total_charges,'trade charges')
        if order.product==Product.DELIVERY:
            self.pending.append((order,note,allocation))
            if order.side==Side.SELL:
                h=self.holding(order.client_id,order.symbol)
                self.update_holding(replace(h,sold_today=h.sold_today+order.quantity))
        else:
            self.positions.append((order,note,allocation))

    def mtm_short(self,client,full=False):
        positions=[p for p in self.positions if p[0].client_id==client]
        required=sum((a.required for o,n,a in positions),D(0))
        available=self.ledger.balances[client]+self.usable_proceeds(client)+self.raw_collateral(client)-losses(positions,self.closes)
        available-=sum((a.required for o,n,a in self.pending if o.client_id==client),D(0))
        return required>0 and available<required*(D(1) if full else D('.8'))

    def start_day(self,day):
        settle(self,day)
        for h in list(self.holdings.values()):
            reserved=sum(o.quantity for o,n,a in self.pending if o.client_id==h.client_id and o.symbol==h.symbol and o.side==Side.SELL)
            self.update_holding(replace(h,sold_today=reserved))

    def end_day(self,day):
        if day in self.reports:
            raise ValueError('Day already closed')
        enforce_mtm(self,day)
        for p in self.positions[:]:
            close_position(self,p,day,timed=True)
        for c,b in self.ledger.balances.copy().items():
            if c in self.previous_negative and b<0:
                self.ledger.post(day,c,-interest(b),'BR-10 interest')
        self.previous_negative={c:b for c,b in self.ledger.balances.items() if b<0}
        self.reports[day]=report(self,day)
        return self.reports[day]
