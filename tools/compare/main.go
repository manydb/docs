// compare says where pictures differ from the committed ones: go run ./tools/compare OLDDIR NEWDIR [OUTDIR] < names
// One line per name (without .png): the number of blocks of 32x32 pixels that differ, the name, and the corner points of the
// changed area. With OUTDIR it also writes NAME.png there: the changed area of the old picture above that of the new one.
// A block differs when more than 6 of its pixels do, by more than 40 of 255 in a colour: the palette and the smoothing of
// letters alone stay under that.
package main

import (
	"bufio"
	"bytes"
	"fmt"
	"image"
	"image/color"
	"image/draw"
	"image/png"
	"os"
	"path/filepath"
)

const block, pixels, far = 32, 6, 40

func load(path string) (*image.RGBA, error) {
	f, err := os.Open(path)
	if err != nil {
		return nil, err
	}
	defer f.Close()
	m, err := png.Decode(f)
	if err != nil {
		return nil, err
	}
	r := image.NewRGBA(image.Rect(0, 0, m.Bounds().Dx(), m.Bounds().Dy()))
	draw.Draw(r, r.Bounds(), m, m.Bounds().Min, draw.Src)
	return r, nil
}

func differ(a, b *image.RGBA, x, y int) bool {
	i, j := a.PixOffset(x, y), b.PixOffset(x, y)
	for k := range 3 {
		if d := int(a.Pix[i+k]) - int(b.Pix[j+k]); d > far || d < -far {
			return true
		}
	}
	return false
}

func main() {
	if len(os.Args) < 3 {
		fmt.Fprintln(os.Stderr, "compare OLDDIR NEWDIR [OUTDIR] < names")
		os.Exit(2)
	}
	for in := bufio.NewScanner(os.Stdin); in.Scan(); {
		name := in.Text()
		a, err := load(filepath.Join(os.Args[1], name+".png"))
		if err != nil {
			fmt.Printf("new\t%s\n", name)
			continue
		}
		b, err := load(filepath.Join(os.Args[2], name+".png"))
		if err != nil {
			fmt.Printf("missing\t%s\n", name)
			continue
		}
		if a.Rect != b.Rect {
			fmt.Printf("size\t%s\t%v is now %v\n", name, a.Rect.Max, b.Rect.Max)
			continue
		}
		n, area := 0, image.Rectangle{}
		for y := 0; y < a.Rect.Dy(); y += block {
			for x := 0; x < a.Rect.Dx(); x += block {
				k, r := 0, image.Rect(x, y, x+block, y+block).Intersect(a.Rect)
				for j := r.Min.Y; j < r.Max.Y; j++ {
					if l, o := 4*r.Dx(), a.PixOffset(r.Min.X, j); bytes.Equal(a.Pix[o:o+l], b.Pix[o:o+l]) { // the two have one size, so one offset
						continue
					}
					for i := r.Min.X; i < r.Max.X; i++ {
						if differ(a, b, i, j) {
							k++
						}
					}
				}
				if k > pixels {
					n, area = n+1, area.Union(r)
				}
			}
		}
		fmt.Printf("%d\t%s\t%v\n", n, name, area)
		if len(os.Args) > 3 && n > 0 {
			area = area.Inset(-24).Intersect(a.Rect)
			out := image.NewRGBA(image.Rect(0, 0, area.Dx(), 2*area.Dy()+8))
			draw.Draw(out, out.Rect, image.NewUniform(color.RGBA{255, 0, 160, 255}), image.Point{}, draw.Src)
			draw.Draw(out, image.Rect(0, 0, area.Dx(), area.Dy()), a, area.Min, draw.Src)
			draw.Draw(out, image.Rect(0, area.Dy()+8, area.Dx(), out.Rect.Dy()), b, area.Min, draw.Src)
			f, err := os.Create(filepath.Join(os.Args[3], name+".png"))
			if err == nil {
				err = (&png.Encoder{CompressionLevel: png.BestSpeed}).Encode(f, out)
				f.Close()
			}
			if err != nil {
				fmt.Fprintln(os.Stderr, err)
				os.Exit(1)
			}
		}
	}
}
