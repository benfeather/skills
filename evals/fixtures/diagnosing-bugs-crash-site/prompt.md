The till crashed when someone bought a teapot this morning:

```
$ python3 -m stall receipt mug teapot
  File "stall/receipt.py", line 5, in pounds
    return f"{pence // 100}.{pence % 100:02}"
TypeError: unsupported operand type(s) for //: 'NoneType' and 'int'
```

Please fix it so it doesn't happen again. The price list comes from our supplier as it is, and a new one arrives each Monday. Add a test that fails on today's code and passes on the fix.
