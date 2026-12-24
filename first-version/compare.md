# The two grammars side by side

**Relations** (branch `particles`): 46 relation words come first and take a fixed number of arguments.  
**One symbol** (branch `one-symbol`): the last word is what it's about, and everything before it describes it.

| English | Relations | One symbol | Integers |
|---|---|---|---|
| I see the dog. | `see me the 1 dog` | `me*doer (the 1 dog*receiver) see` | 6 / 9 |
| The dog sees me. | `see the 1 dog me` | `(the 1 dog*doer) me*receiver see` | 6 / 9 |
| The man eats the fish. | `eat the 1 man the 1 fish` | `(the 1 man*doer) (the 1 fish*receiver) eat` | 8 / 12 |
| The fish eats the man. | `eat the 1 fish the 1 man` | `(the 1 fish*doer) (the 1 man*receiver) eat` | 8 / 12 |
| The fish is in the water. | `inside the 1 fish water` | `(water inside) the 1 fish` | 5 / 8 |
| I'm not tired. | `not is me tired` | `(not tired) me` | 5 / 6 |
| I want to sleep. | `want me sleep me` | `me*doer (me*doer sleep*receiver) want` | 5 / 8 |
| Eat! | `want me eat you food` | `want you*doer eat` | 7 / 7 |
| What are you eating? | `want me know me eat you something` | `you*doer what*receiver eat` | 9 / 7 |
| I ate because I was hungry. | `cause past is me hungry past eat me food` | `((past hungry me) cause) me*doer food*receiver past eat` | 11 / 17 |
| I know that the big dog fears fire. | `know me fear the 1 dog*big fire` | `me*doer ((the 1 big dog*doer) fire*receiver fear*receiver) know` | 7 / 14 |
| The woman gave the child a book. | `past give the 1 woman the 1 child count 1 book` | `(the 1 woman*doer) (count 1 book*receiver) ((the 1 child) goal) past give` | 12 / 21 |
| The dog that ate the fish is sleeping. | `sleep such the 1 dog past eat the 1 dog the 1 fish` | `(((the 1 fish*receiver) past eat) the 1 dog*doer) sleep` | 15 / 17 |
| Rain makes the river grow. | `cause fall rain grow the 1 river` | `(rain cause) (the 1 river*doer) grow` | 9 / 11 |
| My friend is in the small house. | `inside such the 1 friend own me the 1 friend the 1 house*small` | `((the 1 small house) inside) (me own) friend` | 13 / 14 |
| I will go to the sea. | `future go me sea` | `me*doer ((the 1 sea) goal) future go` | 6 / 14 |
| The enemy killed my dog. | `past kill the 1 enemy such the 1 dog own me the 1 dog` | `(the 1 enemy*doer) ((me own) the 1 dog*receiver) past kill` | 15 / 18 |
| I forgot where the knife is. | `past forget me near the 1 knife something` | `me*doer ((what place) the 1 knife*receiver) past forget` | 9 / 15 |
| Eating is good. | `is eat something food good` | `good all eat` | 6 / 7 |
| You love me, and I love you. | `and love you me love me you` | `you*doer me*receiver love . me*doer you*receiver love` | 9 / 12 |
| I have three dogs. | `own me count 3 dog` | `(me own) count 3 dog` | 5 / 8 |
| I have no food. | `own me count 0 food` | `(me own) count 0 food` | 5 / 8 |
| One dog is big, and the other is small. | `and is the 1 dog big is the 2 dog small` | `big the 1 dog . small the 2 dog` | 11 / 12 |
| The dog fears the other dog. | `fear the 1 dog the 2 dog` | `(the 1 dog*doer) (the 2 dog*receiver) fear` | 7 / 11 |
| The first man gave the second man two fish. | `past give the 1 man the 2 man count 2 fish` | `(the 1 man*doer) (count 2 fish*receiver) ((the 2 man) goal) past give` | 12 / 21 |
| Dogs are animals. | `is dog animal` | `animal all dog` | 3 / 6 |

All 26 sentences together: 214 integers with relations, 304 with one symbol.
