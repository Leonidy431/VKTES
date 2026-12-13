// 2D ряд зубьев расчёски: полоса y=0..10 мм (половина шага 20 мм), полуцилиндр d=8 в начале координат.
// Симметрия по y=0 (через центр зуба) и y=10 (между зубьями) = бесконечный ряд. Единицы — мм (масштаб в OpenFOAM).
SetFactory("OpenCASCADE");
r = 4; p2 = 10; xi = -120; xo = 360; lc = 2; lf = 0.25;
Rectangle(1) = {xi, 0, 0, xo - xi, p2};
Disk(2) = {0, 0, 0, r};
BooleanDifference(3) = { Surface{1}; Delete; }{ Surface{2}; Delete; };
Field[1] = Distance; Field[1].CurvesList = {1}; Field[1].Sampling = 200;
Field[2] = Threshold; Field[2].InField = 1; Field[2].SizeMin = lf; Field[2].SizeMax = lc; Field[2].DistMin = 0.3; Field[2].DistMax = 30;
Background Field = 2;
Mesh.MeshSizeExtendFromBoundary = 0; Mesh.MeshSizeFromPoints = 0;
Mesh.Algorithm = 6;
out[] = Extrude {0, 0, 1} { Surface{3}; Layers{1}; Recombine; };
e = 1e-3;
Physical Volume("fluid") = {out[1]};
Physical Surface("inlet") = Surface In BoundingBox{xi-e, -e, -e, xi+e, p2+e, 1+e};
Physical Surface("outlet") = Surface In BoundingBox{xo-e, -e, -e, xo+e, p2+e, 1+e};
Physical Surface("top") = Surface In BoundingBox{xi-e, p2-e, -e, xo+e, p2+e, 1+e};
Physical Surface("bottom") = Surface In BoundingBox{xi-e, -e, -e, xo+e, e, 1+e};
Physical Surface("tine") = Surface In BoundingBox{-r-e, -e, -e, r+e, r+e, 1+e};
Physical Surface("frontBack") = {3, out[0]};
