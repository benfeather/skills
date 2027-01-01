export interface Product {
  sku: string
  pence: number
  stock: number
}

/** What all the products in stock would sell for, in pence. */
export function stockValue(products: Product[]): number {
  return products.reduce((sum, product) => sum + product.pence * product.stock, 0)
}
