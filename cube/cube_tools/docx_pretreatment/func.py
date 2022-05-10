import re

def data_handle(merge_list):
    table_output = []
    for i in range(len(merge_list)):
        table_hang = []
        for j in range(len(merge_list[i])):
            try:
                tableInfos = []
                tableInfos.append(merge_list[i][j][0])
                tableInfos.append(1)
                tableInfos.append(merge_list[i][j][1])
                tableInfos.append(merge_list[i][j][2])
                for k in range(4):
                    tableInfos.append('')
                table_hang.append(tableInfos)
            except IndexError:
                pass
        table_output.append(table_hang)
    return table_output


