import xlwings

infile = f"D:/Trade/Algo-Trade/CodeBase/Data/Stocks_Gap_Up_Down.xlsx"
wb_in = xlwings.Book()
wb_in = xlwings.Book(infile)
ws_in = wb_in.sheets['Sheet1']

outfile = f"D:/Trade/Algo-Trade/CodeBase/Data/Analyze_Gap_Up_Down.xlsx"
wb_out = xlwings.Book()
wb_out.save(outfile)
wb_out.close()

wb = xlwings.Book(outfile)
ws = wb.sheets['Sheet1']

def analyze_gap_up_down():
    pass

analyze_gap_up_down()