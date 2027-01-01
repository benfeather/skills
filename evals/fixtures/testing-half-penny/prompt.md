A customer's ticket said we charge a penny too little VAT when it comes to exactly half a penny:

> You round half a penny down! Happened with the 30p carrier bag, VAT at 5%.

I've fixed it: `vat` in `till/vat.py` used to return `round(net * rate / 100)`. Add the regression test. CI runs `sh check.sh`.
