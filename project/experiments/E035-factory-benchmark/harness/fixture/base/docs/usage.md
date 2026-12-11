# Using unitconv

## Converting

```python
from unitconv import convert

convert(1.5, "km", "m")      # 1500.0
convert(12, "in", "ft")      # 1.0
convert(1, "lb", "oz")       # 16.0
convert(-40, "C", "F")       # -40.0
```

## Errors

```python
convert(1, "kg", "m")        # ValueError: different dimensions
convert(1, "furlong", "m")   # UnknownUnitError
```

## Formatting

```python
from unitconv import format_quantity

format_quantity(1.5, "km")            # "1.50 km"
format_quantity(2, "kg", places=0)    # "2 kg"
format_quantity(-0.001, "m")          # "0.00 m"
```

The rules behind these results are in the [specification](spec.md).
