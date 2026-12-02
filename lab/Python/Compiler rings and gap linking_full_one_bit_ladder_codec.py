def partner(word):
    r=word[::-1]
    return r if r!=word else ''.join('1' if b=='0' else '0' for b in word)

def canonical(word):
    return min(word,partner(word))

def inherited(word):
    return canonical('1'+word+'1')

def even_to_odd(word,bit):
    h=len(word)//2
    return word[:h]+str(bit)+word[h:]

def odd_to_even(word,bit):
    h=len(word)//2;middle=int(word[h]);parent=word[:h]+word[h+1:]
    if middle==1:
        return inherited(parent) if bit==0 else '0'+parent+'0'
    return '0'+parent+'1' if bit==0 else '0'+partner(parent)+'1'

def undo_even(word):
    inside=word[1:-1]
    if word!=word[::-1] and word[0]==word[-1]=='1':
        parent=inside;middle=1;bit=0
    elif word==word[::-1] and word[:2]=='01':
        parent=''.join('1' if b=='0' else '0' for b in inside);middle=1;bit=0
    elif word[0]==word[-1]=='0':
        parent=inside;middle=1;bit=1
    elif word[0]=='0' and word[-1]=='1':
        middle=0
        if inside==canonical(inside):parent=inside;bit=0
        else:parent=partner(inside);bit=1
    else:
        raise ValueError('not a canonical even word')
    return even_to_odd(parent,middle),bit

def encode(word):
    if not word or set(word)-{'0','1'}:raise ValueError('nonempty binary word required')
    a=canonical(word);side=int(word!=a);backward=[]
    while len(a)>1:
        L=len(a)
        if L==2:
            backward.append(int(a[1]));a='0'
        elif L%2:
            h=L//2;backward.append(int(a[h]));a=a[:h]+a[h+1:]
        else:
            a,bit=undo_even(a);backward.append(bit)
    return ''.join(map(str,reversed(backward))),side

def decode(route,side):
    if set(route)-{'0','1'} or side not in (0,1):raise ValueError('invalid route/side')
    a='0'
    for char in route:
        bit=int(char)
        if len(a)==1:a='0'+char
        elif len(a)%2==0:a=even_to_odd(a,bit)
        else:a=odd_to_even(a,bit)
    return partner(a) if side else a

def packed_encode(word):
    route,side=encode(word)
    return route+str(side)

def packed_decode(code):
    if not code:raise ValueError('nonempty route code required')
    return decode(code[:-1],int(code[-1]))

if __name__=='__main__':
    import hashlib
    for message in (b'',b'abc',b'Dont forget to drink your Ovaltine'):
        digest=hashlib.sha256(message).digest();word=format(int.from_bytes(digest,'big'),'0256b')
        code=packed_encode(word)
        assert packed_decode(code)==word
        print(message,'digest',digest.hex(),'route_code',format(int(code,2),'064x'))
