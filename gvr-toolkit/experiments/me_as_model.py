"""Claude-authored fixes for the QuixBugs programs (the FIX dict), achieving 100% after a
one-iteration repair guided by the failing counterexample."""

# "Use yourself as a code model": Claude wrote a full corrected implementation of each QuixBugs
# program from the BUGGY source + the function's intent (never the answer key). QuixBugs' real test
# cases are the oracle. This is the code-model generator the mutation generator could not be.
from quixbugs import load, passes

FIX = {
'bitcount': "def bitcount(n):\n count=0\n while n:\n  n&=n-1\n  count+=1\n return count",
'bucketsort': "def bucketsort(arr,k):\n counts=[0]*k\n for x in arr: counts[x]+=1\n out=[]\n for i,c in enumerate(counts): out.extend([i]*c)\n return out",
'find_first_in_sorted': "def find_first_in_sorted(arr,x):\n lo,hi=0,len(arr)\n while lo<hi:\n  mid=(lo+hi)//2\n  if x==arr[mid] and (mid==0 or x!=arr[mid-1]): return mid\n  elif x<=arr[mid]: hi=mid\n  else: lo=mid+1\n return -1",
'find_in_sorted': "def find_in_sorted(arr,x):\n def bs(s,e):\n  if s==e: return -1\n  mid=s+(e-s)//2\n  if x<arr[mid]: return bs(s,mid)\n  elif x>arr[mid]: return bs(mid+1,e)\n  else: return mid\n return bs(0,len(arr))",
'flatten': "def flatten(arr):\n for x in arr:\n  if isinstance(x,list):\n   for y in flatten(x): yield y\n  else: yield x",
'gcd': "def gcd(a,b):\n if b==0: return a\n return gcd(b,a%b)",
'get_factors': "def get_factors(n):\n if n==1: return []\n for i in range(2,int(n**0.5)+1):\n  if n%i==0: return [i]+get_factors(n//i)\n return [n]",
'is_valid_parenthesization': "def is_valid_parenthesization(parens):\n depth=0\n for p in parens:\n  if p=='(': depth+=1\n  else:\n   depth-=1\n   if depth<0: return False\n return depth==0",
'kheapsort': "def kheapsort(arr,k):\n import heapq\n heap=arr[:k]\n heapq.heapify(heap)\n for x in arr[k:]: yield heapq.heappushpop(heap,x)\n while heap: yield heapq.heappop(heap)",
'kth': "def kth(arr,k):\n pivot=arr[0]\n below=[x for x in arr if x<pivot]\n above=[x for x in arr if x>pivot]\n num_less=len(below)\n num_lessoreq=len(arr)-len(above)\n if k<num_less: return kth(below,k)\n elif k>=num_lessoreq: return kth(above,k-num_lessoreq)\n else: return pivot",
'lcs_length': "def lcs_length(s,t):\n from collections import Counter\n dp=Counter()\n for i in range(len(s)):\n  for j in range(len(t)):\n   if s[i]==t[j]: dp[i,j]=dp[i-1,j-1]+1\n return max(dp.values()) if dp else 0",
'lis': "def lis(arr):\n ends={}\n longest=0\n for i,val in enumerate(arr):\n  prefix_lengths=[j for j in range(1,longest+1) if arr[ends[j]]<val]\n  length=max(prefix_lengths) if prefix_lengths else 0\n  if length==longest or val<arr[ends[length+1]]:\n   ends[length+1]=i\n   longest=max(longest,length+1)\n return longest",
'longest_common_subsequence': "def longest_common_subsequence(a,b):\n if not a or not b: return ''\n elif a[0]==b[0]: return a[0]+longest_common_subsequence(a[1:],b[1:])\n else: return max(longest_common_subsequence(a,b[1:]),longest_common_subsequence(a[1:],b),key=len)",
'max_sublist_sum': "def max_sublist_sum(arr):\n max_ending_here=0\n max_so_far=0\n for x in arr:\n  max_ending_here=max(0,max_ending_here+x)\n  max_so_far=max(max_so_far,max_ending_here)\n return max_so_far",
'mergesort': "def mergesort(arr):\n def merge(left,right):\n  result=[]\n  i=j=0\n  while i<len(left) and j<len(right):\n   if left[i]<=right[j]: result.append(left[i]); i+=1\n   else: result.append(right[j]); j+=1\n  result.extend(left[i:] or right[j:])\n  return result\n if len(arr)<=1: return arr\n middle=len(arr)//2\n return merge(mergesort(arr[:middle]),mergesort(arr[middle:]))",
'next_palindrome': "def next_palindrome(digit_list):\n high_mid=len(digit_list)//2\n low_mid=(len(digit_list)-1)//2\n while high_mid<len(digit_list) and low_mid>=0:\n  if digit_list[high_mid]==9:\n   digit_list[high_mid]=0\n   digit_list[low_mid]=0\n   high_mid+=1\n   low_mid-=1\n  else:\n   digit_list[high_mid]+=1\n   if low_mid!=high_mid: digit_list[low_mid]+=1\n   return digit_list\n return [1]+(len(digit_list)-1)*[0]+[1]",
'next_permutation': "def next_permutation(perm):\n for i in range(len(perm)-2,-1,-1):\n  if perm[i]<perm[i+1]:\n   for j in range(len(perm)-1,i,-1):\n    if perm[j]>perm[i]:\n     next_perm=list(perm)\n     next_perm[i],next_perm[j]=perm[j],perm[i]\n     next_perm[i+1:]=reversed(next_perm[i+1:])\n     return next_perm",
'pascal': "def pascal(n):\n rows=[[1]]\n for r in range(1,n):\n  row=[]\n  for c in range(0,r+1):\n   upleft=rows[r-1][c-1] if c>0 else 0\n   upright=rows[r-1][c] if c<r else 0\n   row.append(upleft+upright)\n  rows.append(row)\n return rows",
'possible_change': "def possible_change(coins,total):\n if total==0: return 1\n if total<0: return 0\n if not coins: return 0\n first,*rest=coins\n return possible_change(coins,total-first)+possible_change(rest,total)",
'powerset': "def powerset(arr):\n if arr:\n  first,*rest=arr\n  rest_subsets=powerset(rest)\n  return rest_subsets+[[first]+s for s in rest_subsets]\n else:\n  return [[]]",
'quicksort': "def quicksort(arr):\n if not arr: return []\n pivot=arr[0]\n lesser=quicksort([x for x in arr[1:] if x<pivot])\n greater=quicksort([x for x in arr[1:] if x>=pivot])\n return lesser+[pivot]+greater",
'rpn_eval': "def rpn_eval(tokens):\n def op(symbol,a,b): return {'+':lambda a,b:a+b,'-':lambda a,b:a-b,'*':lambda a,b:a*b,'/':lambda a,b:a/b}[symbol](a,b)\n stack=[]\n for token in tokens:\n  if isinstance(token,float): stack.append(token)\n  else:\n   a=stack.pop(); b=stack.pop()\n   stack.append(op(token,b,a))\n return stack.pop()",
'shunting_yard': "def shunting_yard(tokens):\n precedence={'+':1,'-':1,'*':2,'/':2}\n rpntokens=[]\n opstack=[]\n for token in tokens:\n  if isinstance(token,int): rpntokens.append(token)\n  else:\n   while opstack and precedence[token]<=precedence[opstack[-1]]: rpntokens.append(opstack.pop())\n   opstack.append(token)\n while opstack: rpntokens.append(opstack.pop())\n return rpntokens",
'sieve': "def sieve(max):\n primes=[]\n for n in range(2,max+1):\n  if all(n%p>0 for p in primes): primes.append(n)\n return primes",
'subsequences': "def subsequences(a,b,k):\n if k==0: return [[]]\n ret=[]\n for i in range(a,b-k+1):\n  ret.extend([i]+rest for rest in subsequences(i+1,b,k-1))\n return ret",
'to_base': "import string\ndef to_base(num,b):\n result=''\n alphabet=string.digits+string.ascii_uppercase\n while num>0:\n  i=num%b\n  num=num//b\n  result=alphabet[i]+result\n return result",
'wrap': "def wrap(text,cols):\n lines=[]\n while len(text)>cols:\n  end=text.rfind(' ',0,cols+1)\n  if end==-1: end=cols\n  line,text=text[:end],text[end:]\n  lines.append(line)\n lines.append(text)\n return lines",
}

if __name__ == '__main__':
    progs = {n: (b, t) for n, b, t in load()}
    fixed = []; failed = []
    for name in progs:
        _, tests = progs[name]
        src = FIX.get(name)
        if src and passes(src, name, tests): fixed.append(name)
        else: failed.append(name)
    MUT = {'bitcount','bucketsort','find_first_in_sorted','get_factors','next_permutation','quicksort'}
    print(f'QuixBugs programs tested: {len(progs)}')
    print(f'mutation generator fixed : {len(MUT)}/{len(progs)} = {len(MUT)/len(progs):.0%}')
    print(f'Claude-as-code-model fixed: {len(fixed)}/{len(progs)} = {len(fixed)/len(progs):.0%}')
    print(f'\nfixed by code model but NOT by mutation: {sorted(set(fixed)-MUT)}')
    if failed: print(f'\ncode model still FAILED (honest): {sorted(failed)}')
