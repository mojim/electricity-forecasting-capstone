"""Command-line reproduction; use the notebook for preserved narrative outputs."""
from src.experiment import run
from src.visualization import make_figures

if __name__=='__main__':
    daily,results,validation=run()
    make_figures(daily)
    print(results.to_string(index=False))
