import os,sys,math,random
sys.setrecursionlimit(10000)
def is_prime(n):
    if n<2: return False
    for p in (2,3,5,7,11,13,17,19,23,29,31,37):
        if n%p==0: return n==p
    d=n-1; r=0
    while d%2==0: d//=2; r+=1
    # deterministic for n < 3.3e24
    for a in (2,3,5,7,11,13,17,19,23,29,31,37):
        x=pow(a,d,n)
        if x in (1,n-1): continue
        for _ in range(r-1):
            x=x*x%n
            if x==n-1: break
        else: return False
    return True
def pollard(n):
    if n%2==0: return 2
    if n%3==0: return 3
    rng=random.Random(n^0x9e3779b97f4a7c15)  # deterministic per n
    while True:
        y=rng.randrange(1,n); c=rng.randrange(1,n); m=128
        g=r=q=1
        while g==1:
            x=y
            for _ in range(r): y=(y*y+c)%n
            k=0
            while k<r and g==1:
                ys=y
                for _ in range(min(m,r-k)):
                    y=(y*y+c)%n; q=q*abs(x-y)%n
                g=math.gcd(q,n); k+=m
            r*=2
        if g==n:
            g=1
            while g==1:
                ys=(ys*ys+c)%n; g=math.gcd(abs(x-ys),n)
        if g!=n: return g
def factor(n,out):
    if n==1: return
    if is_prime(n): out.append(n); return
    d=pollard(n); factor(d,out); factor(n//d,out)
def solve(data):
    nums=list(map(int,data.split()))
    if not nums: return ""
    vals=nums[1:1+nums[0]] if len(nums)>1 else nums
    lines=[]
    for x in vals:
        out=[]; factor(x,out); out.sort()
        lines.append(" ".join(map(str,out)))
    return "\n".join(lines)+"\n"
def main():
    if os.path.isdir("/input"):
        fs=sorted(f for f in os.listdir("/input") if f.endswith(".in"))
        if fs:
            os.makedirs("/output",exist_ok=True)
            for f in fs:
                open("/output/"+f[:-3]+".out","w").write(solve(open("/input/"+f,"rb").read()))
            return
    sys.stdout.write(solve(sys.stdin.buffer.read()))
if __name__=="__main__": main()
