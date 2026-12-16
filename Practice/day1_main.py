import time

def bake_cake(cake_name):
    print(f"{cake_name} is going in the oven")
    time.sleep(5)
    print(f"{cake_name} is in the oven")
    time.sleep(3)
    print(f"{cake_name} is ready")


start = time.time()

Cake1 = bake_cake("Ashish")
Cake2 = bake_cake("Saloni")
print(f"Total time: {time.time() - start:.0f} seconds")


