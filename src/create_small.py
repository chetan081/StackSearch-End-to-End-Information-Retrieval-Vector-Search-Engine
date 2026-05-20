def create_small(input_xml, output_xml, max_rows=1000):
    with open(input_xml, 'r', encoding='utf-8') as fin, open(output_xml, 'w', encoding='utf-8') as fout:
        fout.write('<posts>\n')
        count = 0
        for line in fin:
            if line.strip().startswith('<row '):
                fout.write(line)
                count += 1
            if count >= max_rows:
                break
        fout.write('\n</posts>')

if __name__ == '__main__':
    create_small('data/Posts.xml', 'data/Posts_small.xml', max_rows=1000)