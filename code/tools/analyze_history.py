"""Export objective game statistics without ranking games by wins alone."""
import argparse,csv,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from games.shithead.history import files

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    rows=[]
    for path in files():
        data=json.loads(path.read_text());moves=data.get('movimientos',[])
        rows.append(dict(file=str(path),rules=data.get('reglas','unknown'),deck=data.get('baraja','francesa'),variant=data.get('variante','classic'),three_mode=data.get('three_mode','transparent'),
                         seed=data.get('semilla'),winner=data.get('ganador'),model=data.get('modelo'),turns=len(moves),
                         pickups=sum(a.get('tipo')=='recoger' for a in moves),swaps=sum(a.get('tipo')=='preparar' for a in moves),bytes=path.stat().st_size))
    if not rows:raise SystemExit('No matches found')
    with args.output.open('x',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    print(f'{len(rows)} matches exported to {args.output}')
if __name__=='__main__':main()
