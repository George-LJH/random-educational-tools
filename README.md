# Easy Lang + Codon Chart
## Contents
* Easy Lang V1 and V2
* Codon Chart Solver(Use at your own risk! Not guarenteed to be right!)
### Codon Chart
* Just use the python script ```main.py```
* Follow the prompts
### Easy Lang
---
#### V1
<p>stricter and harder to learn</p>
<strong>Example Code</strong>  
<pre><code>
let x 10 ; 
show "Input Value of Y" ; 
let y number input ; 
let result add x y ; 
show add add add "The result of 10 and " string y " is " string result ; 
</code></pre>
<p>As you can see, this is very hard to write as you have to put a space then a semicolon then another space for every new line, which is one of the reason I made V2</p>

#### V2
---
<p>V2 is much easier to type, and have some other features. For a full list, check <a href="https://s125371.xyz.ci/easy-v2.html">here</a> and click the dropdown.</p>
<strong>Example Code</strong>
<pre><code>
let guess -1
let answer randint 1 100
let min 0
let max 100
while ne answer guess
    show add add add "Input a number from " string min " to " str  max
    let guess input
    if gt guess answer
        let max guess
    endIf
    if lt guess answer
        let max guess
    endIf
endWhile
show "You guessed the number!"
</code></pre>
<img src="guessNumV2.png">
<p>As you can see, that was very easy compared to V1, since we can put programs on new lines.<p>