# Easy Lang + Codon Chart
## Contents
* Easy Lang V1 and V2
* Codon Chart Solver(Use at your own risk! Not guaranteed to be right!)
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
<p>V2 is much easier to type, and have some other features.
<strong>Example Code</strong>
<pre><code>
let guess -1
let answer randint 1 100
let min 0
let max 100
while ne answer guess
    show add add add "Input a number from " str min " to " str max
    let guess int input
    if gt guess answer
        let max guess
    endIf
    if lt guess answer
        let min guess
    endIf
endWhile
show "You guessed the number!"
</code></pre>
<img src="guessNumV2.png">
<p>As you can see, that was very easy compared to V1, since we can put statements on new lines instead of seperating them by semicolons. However, spacing is still enforeced, which is something I doesn't know how to fix since I doesn't know how to make it work correctly.<p>

#### Easy V2 Syntax
---
### Quick Start

Save this as `hello.easy`:

```text
let x 10
if gt x 5
  show uppercase "hello from easy"
endIf
```

## Keyword Reference

<details>
<summary><strong>Logic &amp; Booleans</strong></summary>

| Keyword | Syntax | Description |
| :--- | :--- | :--- |
| `and` | `and <expression1> <expression2>` | Logical AND |
| `or` | `or <expression1> <expression2>` | Logical OR |
| `not` | `not <expression>` | Logical NOT |
| `true` | `true` | Boolean `true` value |
| `false` | `false` | Boolean `false` value |

</details>

<details>
<summary><strong>Control Flow</strong></summary>

| Keyword | Syntax | Description |
| :--- | :--- | :--- |
| `if` | `if <condition> ... endIf` | Conditional branch |
| `while` | `while <condition> ... endWhile` | Conditional loop |

</details>

<details>
<summary><strong>I/O &amp; System</strong></summary>

| Keyword | Syntax | Description |
| :--- | :--- | :--- |
| `show` | `show <expression>` | Print output |
| `let` | `let <variable> <expression>` | Assign a variable |
| `input` | `input` | Read user input |
| `clear` | `clear` | Clear the screen/console |
| `wait` | `wait <seconds>` | Pause execution |
| `exit` | `exit` | Exit the program |

</details>

<details>
<summary><strong>Math &amp; Comparisons</strong></summary>

| Keyword | Syntax | Description |
| :--- | :--- | :--- |
| `add` | `add <expression1> <expression2>` | Addition |
| `subtract` | `subtract <expression1> <expression2>` | Subtraction |
| `multiply` | `multiply <expression1> <expression2>` | Multiplication |
| `divide` | `divide <expression1> <expression2>` | Division |
| `mod` | `mod <expression1> <expression2>` | Modulo / remainder |
| `abs` | `abs <expression>` | Absolute value |
| `neg` | `neg <expression>` | Negate value |
| `randint` | `randint <min> <max>` | Random integer in range |
| `randfloat` | `randfloat <min> <max>` | Random float in range |
| `isEven` | `isEven <expression>` | Check if even |
| `isOdd` | `isOdd <expression>` | Check if odd |
| `eq` | `eq <expression1> <expression2>` | Equal to (`==`) |
| `ne` | `ne <expression1> <expression2>` | Not equal to (`!=`) |
| `gt` | `gt <expression1> <expression2>` | Greater than (`>`) |
| `lt` | `lt <expression1> <expression2>` | Less than (`<`) |
| `gte` | `gte <expression1> <expression2>` | Greater than or equal (`>=`) |
| `lte` | `lte <expression1> <expression2>` | Less than or equal (`<=`) |

</details>

<details>
<summary><strong>Strings &amp; Type Conversion</strong></summary>

| Keyword | Syntax | Description |
| :--- | :--- | :--- |
| `str` | `str <expression>` | Convert to string |
| `int` | `int <expression>` | Convert to integer |
| `uppercase` | `uppercase <expression>` | Convert string to uppercase |
| `lowercase` | `lowercase <expression>` | Convert string to lowercase |
| `len` | `len <expression>` | Get length |
| `getChar` | `getChar <string> <index>` | Get character at index |
| `substring` | `substring <string> <start> <end>` | Extract substring |
| `isDigit` | `isDigit <string>` | Check if string is digits |
| `isString` | `isString <value>` | Check if value is a string |
| `convList` | `convList <string>` | Convert string to list |

</details>

<details>
<summary><strong>Lists</strong></summary>

| Keyword | Syntax | Description |
| :--- | :--- | :--- |
| `list` | `list <count> <item 1> ... <item n>` | Create a list |
| `getItem` | `getItem <index> <list>` | Get item at index |
| `setItem` | `setItem <index> <list> <value>` | Set item at index |
| `delItem` | `delItem <index> <list>` | Delete item at index |
| `appendItem` | `appendItem <list> <value>` | Append item to end |
| `insertItem` | `insertItem <index> <list> <value>` | Insert item at index |

</details>

<details>
<summary><strong>Dictionaries</strong></summary>

| Keyword | Syntax | Description |
| :--- | :--- | :--- |
| `dict` | `dict <count> <key 1> <value 1> ...` | Create a dictionary |
| `getDictItem` | `getDictItem <dictionary> <key>` | Get value by key |
| `setDictItem` | `setDictItem <dictionary> <key> <value>` | Set value by key |
| `delDictItem` | `delDictItem <dictionary> <key>` | Delete entry by key |
| `dictKeys` | `dictKeys <dictionary>` | Get all keys |
| `dictValues` | `dictValues <dictionary>` | Get all values |
| `inDict` | `inDict <key> <dictionary>` | Check if key is in dictionary |
| `hasKey` | `hasKey <dictionary> <key>` | Check if dictionary has key |

</details>

<details>
<summary><strong>Network &amp; JSON</strong></summary>

| Keyword | Syntax | Description |
| :--- | :--- | :--- |
| `httpGet` | `httpGet <url>` | Perform HTTP GET request |
| `parseJson` | `parseJson <json string>` | Parse JSON string |

</details>


## Why I built it
<p>I built all of these because I have always wanted to code a codon chart after I learned about them and I wanted to built a coding language since I thought that was cool a couple years ago.</p>