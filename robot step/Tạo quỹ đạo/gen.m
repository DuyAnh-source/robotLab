close,clear,clc
t = pi/2:0.02:5*pi/2;
t1 = 0:0.002:1;
x = 10+(20+0)*2*t1;
y = 72*ones(1,length(t1));
q1 = ((x + y) - sqrt((x + y).^2 ...
     - 2*(x.^2 + y.^2 - 70^2))) / 2;
q2 = ((60 - x + y) - sqrt((60 - x + y).^2 ...
     - 2*((60 - x).^2 + y.^2 - 70^2))) / 2;
q1 = q1*sqrt(2);
q2 = q2*sqrt(2);
plot(q1);
hold on
plot(q2);

phi1 = q1/0.4*6.28;
phi2 = q2/0.4*6.28;
dphi1 = [phi1 0] - [0 phi1];
dphi2 = [phi2 0] - [0 phi2];
var2 = dphi1(2:(length(dphi1)-1));
var4 = dphi2(2:(length(dphi2)-1));
var1 = abs(dphi1(2:(length(dphi1)-1))*10);
var3 = abs(dphi2(2:(length(dphi2)-1))*10);
T = table(var1', var2', var3', var4');
writetable(T, 'QD3.xlsx');