import datetime
from datetime import time
# import os

def create_html(dict_for_html: dict, html_file: str, py_file="", title="", dscrp1="", dscrp2="", cpr_str=""):
    f = open(html_file, 'w')

    # the html code which will go in the file GFG.html
    # <meta http-equiv="refresh" content="15">
    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    html_initial = f"""<!DOCTYPE html> 
    <html> <head> <title>{title}</title> 
      <style>
            body {{
                font-family: Arial, sans-serif;
                margin: 20px;
                background-color: #f4f4f4;
            }}

            h1 {{
                color: #333;
            }}

            .summary {{
                margin-bottom: 20px;
                font-size: 16px;
            }}

            table {{
                border-collapse: collapse;
                background-color: white;
            }}
        
        th {{
                background-color: #2c3e50;
                color: white;
                cursor: pointer;
                padding: 10px;
            }}

            td {{
                border: 1px solid #ddd;
                padding: 8px;
                text-align: center;
            }}

            tr:nth-child(even) {{
                background-color: #f2f2f2;
            }}

            tr:hover {{
                background-color: #ddd;
            }}

            .pass {{
                color: green;
                font-weight: bold;
            }}
            
        body {{
            background-image: url('D:/Photos/Bibhu/D5200/DSC_0531.jpg');
            background-repeat: no-repeat;
            background-attachment: fixed;
            background-size: 100% 100%;
        }}
        </style>
        
        <script>
        function sortTable(n) {{

            var table, rows, switching, i, x, y, shouldSwitch, dir, switchcount = 0;
            table = document.getElementById("scannerTable");
            switching = true;
            dir = "desc";

            while (switching) {{
                switching = false;
                rows = table.rows;

                for (i = 1; i < (rows.length - 1); i++) {{
                    shouldSwitch = false;
                    x = rows[i].getElementsByTagName("TD")[n];
                    y = rows[i + 1].getElementsByTagName("TD")[n];

                    if (dir == "asc") {{
                        if (String(x.innerHTML) > String(y.innerHTML)) {{
                            shouldSwitch = true;
                            break;
                        }}
                    }}
                    else {{
                        if (String(x.innerHTML) < String(y.innerHTML)) {{
                            shouldSwitch = true;
                            break;
                        }}
                    }}
                }}

                if (shouldSwitch) {{
                    rows[i].parentNode.insertBefore(rows[i + 1], rows[i]);
                    switching = true;
                    switchcount++;
                }}
                else {{
                    if (switchcount == 0 && dir == "desc") {{
                        dir = "asc";
                        switching = true;
                    }}
                }}
            }}
        }}
        </script>
    </head> 
    <body> 
    <h2> {title.upper()} </h2> 
    <br>{dscrp1}
    <br>{dscrp2}
    <p>Latest Run on = <b> {str(current_time)}</b></p>
    <br><p style='background-color:white';><font color='black'> {cpr_str} </font></p>
    """
    full_path = f"<p style='background-color:white';><font color='red' size='5'><b>py {py_file}</b></font></p>"
    html_initial = html_initial + full_path + f'\n<table id="scannerTable">\n'
    html_table = ""

    """
    <tr>   
    <th onclick="sortTable(0)">Stock Name</th> 
    <th onclick="sortTable(1)">LTP</th>  
    </tr>
    """

    # while i < len(lst) :
    key_list = list(dict_for_html.keys())
    key_len = len(key_list)
    record_len = len(dict_for_html[key_list[0]])
    green_lst = ['up', 'Up', 'UP', 'above', 'Above', 'ABOVE']
    red_lst = ['down', 'Down', 'DOWN', 'below', 'Below', 'BELOW']

    # print(dict_for_html)
    # print(dict_for_html[key_list[0]][0])
    # print(dict_for_html[key_list[1]][0])
    # print(dict_for_html[key_list[2]][0])

    for i in range(0, record_len):
        html_table = html_table + "<tr>"
        #t = f'th onclick="sortTable({i})"' if i == 0 else "td"
        for j in range(0, key_len):
            value_str = dict_for_html[key_list[j]][i]
            value_html = value_str
            if any(item in value_str for item in green_lst):
                value_html = f'<b><font color="green">{value_str}</font></b>'
            if any(item in value_str for item in red_lst):
                value_html = f'<b><font color="red">{value_str}</font></b>'
            if i == 0 :
                html_table = html_table + f'<th onclick="sortTable({j})"> {value_html} </th>\n'
            else :
                html_table = html_table + f'<td> {value_html} </td>'
        html_table = html_table + "</tr>\n"

    html_ending = f""" </table>    </body>    </html> """

    final_html = html_initial + html_table + html_ending
    # writing the code into the file
    f.write(final_html)
    # close the file
    f.close()
